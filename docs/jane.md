# Jane · A CPU-only web export

[Watch the film with captions](https://jamiewiggautomation.au/portfolio/#studio) · [Web MP4](../media/Jane-48AI-30s.mp4) · [Source MP4](https://jamiewiggautomation.au/portfolio/Jane-48AI-Original.mp4)

Jane is an AI presenter. The 24-app trial she describes used virtual devices. This experiment asks a different question. How quickly can a laptop make a finished portrait video small enough to play on the web?

## The experiment

On 29 December 2026 I ran three sequential exports on an Apple A18 Pro with six CPU cores and 8 GiB of memory. FFmpeg 9.1 decoded H.264 in software, then encoded video with libx264 and audio with AAC. All three exports had the same SHA-256 digest. The result preserves the 30-second timeline, 900 frames, 512 × 910 resolution, 30 fps and spoken soundtrack. Compression is lossy.

| Run | Elapsed seconds | CPU seconds | Mean cores used | Peak process memory |
|---|---:|---:|---:|---:|
| 1 | 6.028 | 17.750 | 2.94 | 134.7 MiB |
| 2 | 6.012 | 18.244 | 3.04 | 136.9 MiB |
| 3 | 5.947 | 17.957 | 3.02 | 135.6 MiB |

I measured elapsed time with a monotonic clock around each FFmpeg process. CPU seconds combine user and system time from macOS wait4. Dividing that total by elapsed seconds gives average CPU cores used. Peak memory is the resident set size for FFmpeg. The file shrank from 18,199,503 to 3,581,660 bytes, a reduction of 80.3%.

## Reproduce the export

Save the source MP4 as Jane-48AI-Original.mp4. Use an FFmpeg build with libx264. Other builds can produce different bytes.

```sh
ffmpeg -nostdin -hide_banner -loglevel error -xerror -hwaccel none -threads 2 -c:v h264 -i Jane-48AI-Original.mp4 -map 0:v:0 -map 0:a:0 -map_metadata -1 -c:v libx264 -threads 3 -preset medium -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart -n jane-web.mp4
```

| File | SHA-256 |
|---|---|
| Source | `36962b3d28876eed57f96b1d1363072b06e3214754e88f0f668d9d738462620c` |
| Web export | `2bf285ccaeb5de10a2005daf63603d0f1908b3863a3c5d901c6435400c55bf94` |

## What the measurements cover

This test starts with a finished video. It excludes the original visual generation, voice synthesis, animation, editing, quality checks and upload. No GPU rental or paid API call was needed for these exports. Electricity, equipment and labour are separate costs. The original production cost and render time remain unverified.
