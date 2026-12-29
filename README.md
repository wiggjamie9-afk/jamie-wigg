# Jamie Wigg · 48 AI

**AI systems and automation developer** · Perth, Western Australia · UTC+8 · Available for remote roles and contracts

I build practical software for small businesses. I use Python, browser automation and media tools to make repetitive work easier to check. These five projects show how I handle ambiguous input, test failure paths and decide whether a change is worth releasing.

[Open the live portfolio](https://jamiewiggautomation.au/portfolio/) · [Watch the 65-second résumé](https://jamiewiggautomation.au/portfolio/#resume) · [Email Jamie](mailto:wiggjamie9@gmail.com) · [Interactive portfolio source](index.html) · [Engineering notes](docs/decisions.md)

![Jamie Wigg, founder of 48 AI, with a four-leaf wireframe illustration](docs/portfolio.jpg)

## Meet Jane · 30 seconds

[Watch Jane with captions](https://jamiewiggautomation.au/portfolio/#studio) · [Open the MP4](media/Jane-48AI-30s.mp4) · [Read the export measurements](docs/jane.md)

Jane, the 48 AI presenter, introduces Tommy’s earlier app testing trial. I used a software encoder to reduce the finished video from 18.2 MB to 3.6 MB. Three exports on my Mac took a median of 6.01 seconds and produced identical files.

## Try the work

Clone just this showcase branch or [download the ZIP](https://github.com/wiggjamie9-afk/jamie-wigg/archive/refs/heads/48ai-showcase.zip).

```sh
git clone --depth 1 --single-branch --branch 48ai-showcase https://github.com/wiggjamie9-afk/jamie-wigg.git 48ai-showcase
cd 48ai-showcase
```

Open **index.html** in a current browser. It includes the graphics, the full Jane film with sound, a scheduling experiment and controls for replaying failures. Keep the media folder beside the HTML file for offline playback.

Run the Python examples from the repository root with Python 3.11 or newer. The core examples use only the standard library.

```sh
python3 -m showcase
python3 -m unittest discover -v
```

| Project | Code to inspect | Evidence from my project |
|---|---|---|
| Terry Radar | [Decision rules and SQLite history](showcase/terry.py) | A replay of two digests found eight repeated rows and five distinct articles among 20 visible entries. |
| AI9 Trinity | [Scheduler comparison](showcase/scheduling.py) | The candidate reduced simulated completion time by 2.77% across 36 paired cases. I held the change because it missed the 5% target. |
| Tommy Titan | [Coverage checks](showcase/matrix.py) | 128 browser checks across 32 apps passed in a scoped rerun. Try the included failure case. |
| 48 AI Studio | [MP4 inspector](showcase/studio.py) | [Three CPU exports](docs/jane.md) produced identical 900-frame files with audio. |
| SoundSphere Infinity | [Stereo cancellation measurement](showcase/mono.py) | In four recordings the new effect reduced 95th-percentile extra mono loss on three tracks. The duet regressed. |

## Check the accompanying video

Download the video résumé separately. With FFmpeg's ffprobe on your path, run the following command from the repository, replacing the path if necessary.

```sh
python3 -m showcase --video ../Jamie-Wigg-Video-Resume.mp4
```

This checks the video contract and returns a nonzero exit status if it fails. It does not assess the quality of narration. The tests also work without the video.

## Scope

I designed and directed these projects with AI-assisted development. This repository includes the Terry filter and four small, purpose-built examples of the techniques behind my projects. The examples use synthetic data and selected aggregate measurements. They do not contain my production services, credentials, customer records or personal email exports.

The 25 tests in this repository cover the examples. The historical project results above come from separate test runs. Test automation is configured for GitHub Actions. No cloud run is required to inspect the work locally.

Created by Jamie Wigg · December 2026
