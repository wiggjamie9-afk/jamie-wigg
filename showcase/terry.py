#!/usr/bin/env python3
"""Read-only Terry radar. Raw feeds cannot attest to their own eligibility."""
import argparse
import collections
import datetime as dt
import email.policy
import json
import re
import sqlite3
import sys
import unicodedata
from email.parser import BytesParser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode

PERTH = dt.timezone(dt.timedelta(hours=8))
MAX_AGE = {"job": 45, "project": 21}
RECHECK = 2
THRESHOLD = 35

def norm(s):
    return " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC",s).lower()))

def key(url):
    try:
        p = urlsplit(url.strip())
        host = (p.hostname or "").lower().removeprefix("www.")
        if (p.scheme not in ("https","http") or "." not in host or p.username is not None
                or re.search(r"[\s\\\x00-\x1f]",url) or p.port not in (None,80,443)):
            return ""
        q = sorted((k,v) for k,v in parse_qsl(p.query,keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in
                   {"fbclid","gclid","gh_src","ashby_source","ref_src","mc_cid","mc_eid"})
        path = p.path.rstrip("/")
        if host == "upwork.com" and (m := re.search(r"_~(\d+)$",path)):
            return "upwork.com/~" + m[1]
        return host+path+("?" + urlencode(q) if q else "")
    except ValueError:
        return ""

class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out = []
        self.hide = False
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style","head"}:
            self.hide = True
        if tag in {"p","br","div","li","tr"}:
            self.out.append("\n")
    def handle_endtag(self,tag):
        if tag in {"script","style","head"}:
            self.hide = False
    def handle_data(self,data):
        if not self.hide:
            self.out.append(data)

def parse_mail(body):
    parser = Visible()
    parser.feed(body)
    parser.close()
    s = "".join(parser.out)
    header = re.search(r"scan\s*[-–]\s*(\d{8}).*?scanned\s+(\d+).*?across\s+(\d+).*?top\s+(\d+)",s,re.I|re.S)
    meta = {}
    if header:
        stamp,n,b,top = header.groups()
        meta.update(scan=stamp, scanned=int(n),boards=int(b),claimed=int(top))
    rows = []
    blocks = re.split(r"(?m)(?=^[ \t]*\[\d+\]\[(?:GIG|JOB|PROJECT)\])",s)
    for block in blocks:
        match = re.match(r"\s*\[(\d+)\]\[(GIG|JOB|PROJECT)\]\s*([^\n]+)\n\s*([^|\n]+)\s*\|\s*([^|\n]+)\s*\|\s*(https?://[^\s<>]+)",block)
        if match:
            score,tag,title,board,pay,url = (x.strip() for x in match.groups())
            rows.append(dict(title=title,url=url,board=board,pay=pay,terry_score=int(score),terry_type=tag))
    if not rows or len(rows) != len(re.findall(r"\[\d+\]\[(?:GIG|JOB|PROJECT)\]",s)):
        raise ValueError("Missing or malformed Terry rows. Check export format.")
    meta.update(visible=len(rows),count_mismatch=meta.get("claimed",len(rows)) != len(rows))
    return rows,meta

def load(path):
    ext = path.suffix.lower()
    if ext == ".eml":
        mail = BytesParser(policy=email.policy.default).parsebytes(path.read_bytes())
        part = mail.get_body(preferencelist=("html","plain"))
        if not part:
            raise ValueError("Missing email body")
        return parse_mail(part.get_content())
    text = path.read_text(encoding="utf-8-sig")
    if ext in {".json",".jsonl",".ndjson"}:
        rows = json.loads(text) if ext==".json" else [json.loads(x) for x in text.splitlines() if x.strip()]
        if not isinstance(rows,list) or not all(isinstance(r,dict) for r in rows):
            raise ValueError("Expected an array of records")
        return rows,dict(visible=len(rows))
    return parse_mail(text)

def val(obj,k):
    return str(obj.get(k) or "").strip()

def ledger(rows):
    ix = {}
    for row in rows:
        k = key(val(row,"url"))
        if not k or k in ix or not val(row,"title"):
            raise ValueError("Missing or duplicate evidence identity")
        if not all(isinstance(v,str) for v in row.values()):
            raise ValueError("Evidence fields must be strings")
        ix[k] = row
    return ix

# Each family earns points once, regardless of repetition.
WEIGHTS = [
    ("AI9 agents",25,r"llms?|agentic|ai agents?|ai engineer|ai developer|rag|tool calling|openai|voice agents?|machine learning"),
    ("48 AI workflows",20,r"workflows?|automations?|automate|n8n|zapier|make\.com"),
    ("Python and integrations",15,r"python|fastapi|apis?|webhooks?|oauth|typescript"),
    ("Tommy testing",12,r"tests?|tested|testing|qa|playwright|appium|evals?|evaluations?|regression|error handling|retries|monitoring"),
    ("Lead and voice systems",12,r"crm|hubspot|leads?|receptionists?|voice|telephony|twilio|speech|goHighLevel"),
    ("Web and deployment",10,r"web apps?|saas|full[ -]stack|docker|linux|deploy(?:ment)?|containers|dashboards?|background jobs|backend|postgresql|react"),
    ("Media pipelines",6,r"ffmpeg|video processing|audio processing|transcription|tts|asr|ugc")
]
def fit(text):
    return {label:w for label,w,pattern in WEIGHTS if re.search(r"\b(?:"+pattern+r")\b",text,re.I)}

ARTICLE = re.compile(r"^(?:how to|how i|why you|what is|learn to|a guide|the (?:ultimate|complete|beginner s) guide|professional development for|tips for|guide to|the best|a beginners guide|ways to|tutorial|course|webinar|\d+ (?:step|tips|ways|best|reasons|things|lessons))\b|\b(?:writing lessons|wish they knew|tips for beginners|tutorial for|explained|a beginner s guide|career advice|step by step guide|tips and tricks|tutorial|course for|guide for|free course)\b")
EXPIRED = re.compile(r"\b(?:not (?:currently )?(?:accepting|hiring|open)|no longer (?:available|accepting|taking|open|hiring)|applications? (?:are |have been )?closed|has (?:already )?(?:expired|been filled|been closed|been removed)|this (?:job|project) is unavailable|(?:job|position|listing|vacancy|project|role|posting|applications?|bidding|proposals?) (?:is |has been |has |are |now )?(?:closed|expired|filled|removed|cancelled|canceled|awarded)|deadline (?:has )?passed|applications? have closed)\b")
RESTRICT = re.compile(r"\b(?:not remote|no remote|on site required|onsite required|office attendance|in office required|remote (?:usa?|uk|canada|europe|emea|germany)|(?:usa?|united states|uk|europe|canada|india|eu|emea|north america|sydney|melbourne|eastern states) (?:residents? |applicants? |candidates? )?only|(?:exclud(?:e|es|ing)|except|outside|not in|no|not available in) (?:australia|au|wa|western australia|perth)|(?:must|need to) (?:live|reside|be (?:located|based)) in (?:the )?(?!australia\b|perth\b|western australia\b)\w+|(?:usa?|uk|eu|canadian) (?:work authori[sz]ation|citizenship|citizens? only|residency) required)\b")
UNCLEAR = re.compile(r"\b(?:hybrid(?! search)|on site|onsite|office days|commut\w*|relocat\w*|time zones?|timezones?|overlap|working hours|business hours|citizen\w*|work rights|work permit|authori[sz]ed to work|clearance|travel required|must reside|must be based|location restrictions|restricted to|except|excluding|residents only|limited to|only (?:accepting|open|available|hiring)|must (?:live|work)|required hours|week in (?:the )?office|(?:us|uk|au|eu|australian) based only|within (?:the )?(?:usa?|uk|eu)|based in (?:the )?(?:usa?|uk|canada|sydney|melbourne)|(?:us|uk|eu|canada|australia) based candidates|residency|aest|aedt|pst|est|cet|utc [0-9]|western australia excluded)\b")
AU = {"australia","australia only","au","perth","perth wa","perth australia","western australia","australia wide","anywhere in australia","worldwide","anywhere","anywhere in the world"}
NO_AU = {"usa","us","united states","united states only","canada","uk","united kingdom","europe","eu","emea","india","north america","canada uk germany","us only","usa only","sydney only","melbourne only"}

def expiry(s,now):
    if len(s)==10:
        return dt.date.fromisoformat(s)<now.date()
    instant = dt.datetime.fromisoformat(s.replace("Z","+00:00"))
    if instant.tzinfo is None:
        raise ValueError("Ambiguous time")
    return instant<=now

def assess(r,e,now):
    title = val(r,"title")
    url = val(r,"url")
    source = val(e,"source_url") or url
    desc = val(e,"description")
    raw = " ".join(val(r,k) for k in ("description","location","restrictions","workplace"))
    content = norm(" ".join((title,raw,desc,val(e,"restrictions"),val(e,"activity"))))
    t = norm(title)
    k = key(url)
    kind = val(e,"kind").lower()
    points = fit(title+" "+desc)
    out = dict(title=title,url=url,source_url=source,kind=kind or "unknown",
               fit=sum(points.values()),matched=points,detail=e)
    def result(decision,why):
        return dict(out,decision=decision,reason=why)
    if not t or not k or not isinstance(r.get("title"),str):
        return result("review","invalid_identity")
    if e and norm(e["title"])!=t:
        return result("review","title_changed")
    if (ARTICLE.search(t) or re.search(r"/(?:blog|articles?|guides?|tutorials?|learn|resources|courses|advice)/",k.lower())
        or any(norm(val(a,"kind")) in {"article","blogposting","course","tutorial","article page"} for a in (r,e))):
        return result("reject","article")
    if re.search(r"\b(?:talent (?:pool|network|community)|expressions? of interest|register your interest|future openings|open application|seeking work)\b",content) or kind=="pool":
        return result("reject","no_specific_opening")
    if any(val(a,"status").lower() in {"closed","expired","filled","awarded","removed","cancelled","canceled","404","410"} for a in (r,e)) or EXPIRED.search(content):
        return result("reject","closed")
    try:
        for a in (r,e):
            for field in ("validThrough","valid_through","deadline","expires_at","expires","closing_date"):
                if val(a,field) and expiry(val(a,field),now):
                    return result("reject","expired")
        posted = val(e,"posted") or val(r,"posted")
        if posted:
            age = (now.date()-dt.date.fromisoformat(posted)).days
            if age<0:
                return result("review","future_post")
            if age>MAX_AGE.get(kind,45):
                return result("reject","stale")
    except ValueError:
        return result("review","invalid_date")
    location = norm(val(e,"location"))
    mode = norm(val(e,"workplace"))
    if norm(val(r,"workplace")) in {"hybrid","onsite","on site","office"} or norm(val(r,"location")) in NO_AU or mode in {"hybrid","onsite","on site","office"} or RESTRICT.search(content) or location in NO_AU:
        return result("reject","outside_perth_remote")
    if re.search(r"\b(?:copywriter|freelance writer|content writer|data entry clerk|food blogger|ghost writer)\b",t):
        return result("reject","outside_portfolio")
    if not e:
        return result("review","need_source_check")
    if (not key(source) or not source.startswith("https://") or val(e,"source_type") not in {"employer","ats","marketplace"}
        or kind not in MAX_AGE or val(e,"status")!="open" or not val(e,"posted") or len(desc.split())<8 or not val(e,"organisation")):
        return result("review","listing_unconfirmed")
    activity = norm(val(e,"activity"))
    if re.search(r"\b(?:0 openings|no openings|no vacancies|not available|unverified|unknown|no proposals accepted)\b",activity):
        return result("review","no_open_signal")
    if not re.search(r"\b(?:[1-9]\d* openings?|apply now|accepting applications|accepting proposals|open for bidding|proposals|apply for this job|submit application)\b",activity):
        return result("review","no_open_signal")
    try:
        checked = dt.date.fromisoformat(val(e,"checked"))
        if not (0 <= (now.date()-checked).days <= RECHECK) or checked<dt.date.fromisoformat(posted):
            return result("review","recheck_source")
    except ValueError:
        return result("review","invalid_check_date")
    if mode not in {"remote","fully remote","100 remote","remote job","telecommute"} or location not in AU:
        return result("review","remote_au_unverified")
    if kind=="project":
        # Proposal counts alone are historical. Require recent client or bidding evidence.
        days=val(e,"last_viewed_days")
        if val(e,"hire_signal")!="none_shown" or not (
            "open for bidding" in activity or "accepting proposals" in activity
            or (days.isascii() and days.isdigit() and len(days)<=3 and int(days)<=7)
        ):
            return result("review","project_activity_unconfirmed")
    if val(r,"location") and norm(val(r,"location")) not in AU:
        return result("review","conflicting_location")
    if val(r,"workplace") and norm(val(r,"workplace")) not in {"remote","fully remote","100 remote","remote job","telecommute"}:
        return result("review","conflicting_location")
    if val(r,"restrictions").lower() not in {"","none"} or val(e,"restrictions")!="none" or UNCLEAR.search(content) or val(e,"hold"):
        return result("review","conditions_unresolved")
    if out["fit"]<THRESHOLD or not any(x in points for x in ("AI9 agents","48 AI workflows","Python and integrations")):
        return result("reject","outside_portfolio")
    return result("ranked","source_checked")

def identities(row):
    keys = {"url:"+k for k in (key(row["url"]),key(row["source_url"])) if k}
    e = row["detail"]
    org = norm(val(e,"organisation"))
    ref = val(e,"reference")
    if org and ref:
        keys.add("ref:"+org+":"+ref)
    elif org and row["kind"]=="job":
        keys.add("job:"+org+":"+norm(row["title"])+":"+norm(val(e,"location")))
    return keys

def evaluate(files,index,now,db):
    reports,rows = [],[]
    for path in files:
        batch,meta = load(path)
        reports.append(dict(file=path.name,**meta))
        for r in batch:
            e = index.get(key(val(r,"url")),{})
            item = assess(r,e,now)
            rows.append(dict(item,file=path.name,row=len(rows)+1))
    # Prefer a verified copy to a mirror without evidence, but suppress conflicting status.
    blocked = set()
    for row in rows:
        if row["reason"] in ("closed","expired","outside_perth_remote","title_changed"):
            blocked.update(identities(row))
    seen = {}
    for row in sorted(rows,key=lambda x:(x["decision"]!="ranked",x["row"])):
        keys = identities(row)
        if keys & blocked and row["decision"]=="ranked":
            row.update(decision="review",reason="conflicting_evidence")
        prior = [seen[k] for k in keys if k in seen]
        if prior:
            row.update(original_reason=row["reason"],decision="duplicate",reason="same_batch",duplicate_of=min(prior))
        elif row["decision"]=="ranked":
            previous = [db.execute("SELECT day FROM notified WHERE id=?",(k,)).fetchone() for k in sorted(keys)]
            if any(previous):
                row.update(decision="duplicate",reason="previous_shortlist",last_seen=max(x[0] for x in previous if x))
        for k in keys:
            seen.setdefault(k,min(prior) if prior else row["row"])
    ranked = sorted((x for x in rows if x["decision"]=="ranked"),key=lambda x:(-x["fit"],-dt.date.fromisoformat(x["detail"]["posted"]).toordinal(),x["url"]))
    for n,row in enumerate(ranked,1):
        row["rank"] = n
    return dict(as_of=now.isoformat(),inputs=reports,total=len(rows),
                counts=dict(collections.Counter(x["decision"] for x in rows)),
                shortlist=[r["row"] for r in ranked],audit=rows)

def run(files,index,now,history=":memory:",remember=False,output=None):
    db = sqlite3.connect(history,timeout=10)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS notified(id TEXT PRIMARY KEY, day TEXT NOT NULL)")
            report = evaluate(files,index,now,db)
            if remember:
                for x in report["audit"]:
                    if x["decision"]=="ranked":
                        db.executemany("INSERT INTO notified VALUES(?,?)",[(k,now.date().isoformat()) for k in identities(x)])
            if output:
                output(report)
            return report
    finally:
        db.close()

def brief(report):
    """Private plain-text digest. Only display qualifying rows."""
    items=[report["audit"][i-1] for i in report["shortlist"]]
    jobs=sum(x["kind"]=="job" for x in items)
    lines=[f'Terry | {report["as_of"][:10]} Perth | {jobs} jobs, {len(items)-jobs} projects',
           f'{report["total"]} rows checked | '+", ".join(f"{v} {k}" for k,v in sorted(report["counts"].items()))]
    for meta in report["inputs"]:
        if meta.get("count_mismatch"):
            lines.append(f'Count warning | {meta["file"]} claimed {meta["claimed"]}, showed {meta["visible"]}')
    if not items:
        lines.append("No new verified portfolio matches.")
    for row in items:
        e=row["detail"]
        lines.extend(["",f'{row["rank"]}. {row["title"]} | {row["fit"]}/100 | {row["kind"]}',
                      f'{e["organisation"]} | {e.get("pay","Pay undisclosed")}',
                      f'{e["workplace"]}, {e["location"]} | checked {e["checked"]} | {e["activity"]}',
                      ", ".join(row["matched"]),e.get("note",""),row["source_url"]])
    return "\n".join(" ".join(line.split()) for line in lines)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="+",type=Path,help="Terry HTML, text, EML, JSON or JSONL, oldest first")
    p.add_argument("--evidence",type=Path,help="Trusted JSON ledger separate from the feeds")
    p.add_argument("--as-of",help="Replay date in Perth (end of day) or ISO timestamp with UTC offset")
    p.add_argument("--brief",action="store_true",help="Private text digest instead of full audit JSON")
    p.add_argument("--history",help="Local SQLite database of previously shortlisted listings")
    p.add_argument("--remember",action="store_true",help="Record ranked results in history after successful output")
    args=p.parse_args()
    if args.remember and (not args.history or args.as_of):
        p.error("--remember requires --history and a live clock")
    try:
        now=dt.datetime.now(PERTH)
        if args.as_of:
            now=dt.datetime.fromisoformat(args.as_of.replace("Z","+00:00"))
            if len(args.as_of)==10:
                now=dt.datetime.combine(now.date(),dt.time.max,PERTH)
            if not now.tzinfo:
                raise ValueError("Supply an offset for replay times")
            now=now.astimezone(PERTH)
        index=ledger(load(args.evidence)[0]) if args.evidence else {}
        run(args.files,index,now,args.history or ":memory:",args.remember,
            lambda r:print(brief(r) if args.brief else json.dumps(r,ensure_ascii=False,indent=2),flush=True))
    except (ValueError,OSError,sqlite3.Error) as exc:
        p.error(str(exc))

if __name__=="__main__":
    main()
