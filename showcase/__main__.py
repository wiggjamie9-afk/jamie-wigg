"""Run five small local demonstrations with no API credentials."""
import argparse
import datetime as dt
from . import terry, matrix, studio, mono, scheduling

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--video", help="Check a local copy of the 65-second video resume")
args = parser.parse_args()
now = dt.datetime(2026, 12, 29, tzinfo=terry.PERTH)
article = {"title": "How to land an AI gig", "url": "https://example.org/blog/1"}
print("Terry Radar |", terry.assess(article, {}, now)["reason"])
gain = scheduling.gain(442, 429.75)
print(f"AI9 Trinity | {gain:.2f}% vs 5% target |", "hold" if gain < 5 else "review")
plan = list(matrix.browser_plan())
print("Tommy Titan | injected failure", matrix.verify(plan, [(k, i != 107) for i, k in enumerate(plan)]).failed)
checks = range(100)
bad = matrix.verify(checks, [(i, i != 99) for i in checks])
print("48 AI Studio | 99/100 accepted?", bad.ok)
if args.video:
    errors = studio.problems(studio.inspect(args.video), 65, 1600, 900)
    print("Media validation |", errors or "pass")
    if errors:
        raise SystemExit(1)
print("SoundSphere Infinity | one silent channel | %.4f dB loss" % mono.loss([1, -1], [0, 0]))
