"""Read local MP4 stream metadata with ffprobe. No network input."""
from fractions import Fraction
from pathlib import Path
import subprocess
import json
import math


def inspect(path):
    file = Path(path).resolve(strict=True)
    if not file.is_file() or file.suffix.lower() != ".mp4":
        raise ValueError("Expected a local MP4")
    args = ["ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-f", "mov", "-show_streams", "-show_format", "-of", "json", str(file)]
    return json.loads(subprocess.check_output(args, timeout=20))


def problems(meta, seconds, width, height):
    """Check a one-video, one-audio delivery contract."""
    streams = meta.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video) != 1 or len(audio) != 1 or len(streams) != 2:
        return ["stream count"]
    v, a = video[0], audio[0]
    issues = []
    if (v.get("width"), v.get("height")) != (width, height):
        issues.append("dimensions")
    if (v.get("codec_name"), a.get("codec_name")) != ("h264", "aac"):
        issues.append("codec")
    try:
        fps = Fraction(v["avg_frame_rate"])
        if fps <= 0 or abs(int(v["nb_frames"]) - fps * seconds) > 1:
            issues.append("frame count")
        for stream in [v, a, meta["format"]]:
            if not math.isclose(float(stream["duration"]), seconds, abs_tol=0.1):
                issues.append("duration")
                break
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        issues.append("incomplete metadata")
    return issues
