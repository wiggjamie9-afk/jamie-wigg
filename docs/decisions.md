# Five decisions behind the demos

## 01 · Terry Radar

I separate collection from verification. A board saying “remote” is insufficient to establish eligibility in Perth. A second input records applicant location, closing date, source type and recent activity. Review items stay out of the history table so they can qualify later. Tracking parameters are stripped while job identifiers remain intact.

The original regression suite had 79 tests. The example repository omits private fixtures. For a synthetic input, save the following array as sample.json.

```json
[
  {"title":"How to win freelance work","url":"https://example.org/blog/work"},
  {"title":"AI developer","url":"https://example.org/jobs/101"},
  {"title":"AI developer","url":"https://example.org/jobs/101?utm_source=test"}
]
```

Run `python3 -m showcase.terry sample.json`. Expect one article rejection, one review awaiting source evidence and one duplicate. The parser is rule-based and may miss unusual language.

## 02 · AI9 Trinity

The historical comparison paired 36 scenarios with six tasks each. Total virtual completion time changed from 442.00 s to 429.75 s. The candidate won 11 cases and tied 25. Planner overhead rose from 33.768 ms to 446.615 ms. I left the candidate disabled. These are simulations, so I would need measured worker timings before estimating actual savings.

The standalone allocator illustrates how job ordering changes completion time for two identical workers. Try [2, 2, 4] in arrival order and longest first. The finish time changes from six to four units. This teaching fixture is separate from the historical algorithm.

## 03 · Tommy Titan

A total can hide a missing check. The example compares the exact set of planned identities with the reported rows and flags duplicate IDs, unexpected IDs, failures or omissions. Try replacing one passing ID with another passing ID in the tests.

The 32-app run used Chromium at desktop and phone sizes plus Firefox and WebKit at phone size. Initial WebKit media failures were resolved in the test environment. The rerun covered browser behaviour with fixture data. Real devices and live transactions require further checks.

## 04 · 48 AI Studio

For Jane V8, each of three machines reported 100 passing checks. A deliberately faulty result with 99 passes was rejected. The interactive page now plays a separate [full-length Jane export](jane.md). The MP4 inspector demonstrates a separate deliverable check using ffprobe. It compares dimensions, stream counts, codecs, frame rate, frame count and duration.

## 05 · SoundSphere Infinity

To estimate loss during mono playback, I compare average left and right power with the power of their sample-by-sample mean. The difference from the source, floored at zero, is extra loss. Silent windows are excluded. Opposite channels cancel completely.

The development comparison used 411 qualifying one-second windows. Pooled 95th-percentile extra loss changed from 0.193 to 0.043 dB. The duet moved from 0.0038 to 0.0193 dB. The pooled median also got worse, from 0.0003 to 0.0075 dB. These small differences need a listening study with unseen recordings.

## Credits

Jamie Wigg, 48 AI. The portfolio embeds Space Grotesk under the [SIL Open Font License](Space-Grotesk-OFL.txt). Jane is an AI presenter. The media folder includes the full video, a poster and English captions. The technical demonstrations are designed for offline review.
