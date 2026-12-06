"""ffmpeg helpers: clip duration and still frames for evidence."""

import json
import logging
import shutil
import subprocess
from pathlib import Path

log = logging.getLogger(__name__)


def _ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    import imageio_ffmpeg  # bundled binary, so no system install is needed

    return imageio_ffmpeg.get_ffmpeg_exe()


def duration_sec(path: Path) -> float | None:
    """Clip length in seconds, or None if it can't be read."""
    probe = shutil.which("ffprobe")
    try:
        if probe:
            out = subprocess.run(
                [
                    probe,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "json",
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=30,
                check=True,
            ).stdout
            return float(json.loads(out)["format"]["duration"])
        import imageio_ffmpeg

        return float(imageio_ffmpeg.count_frames_and_secs(str(path))[1])
    except Exception:
        log.warning("Could not read duration of %s", path.name)
        return None


def extract_frame(video: Path, at_sec: float, out: Path) -> bool:
    """Save one JPEG still at the given time. Returns False if it fails."""
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        _ffmpeg(),
        "-y",
        "-loglevel",
        "error",
        "-ss",
        f"{max(at_sec, 0):.2f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-vf",
        "scale=640:-2",
        "-q:v",
        "4",
        str(out),
    ]
    try:
        subprocess.run(cmd, capture_output=True, timeout=60, check=True)
        return out.exists()
    except Exception:
        log.warning("Could not extract a frame at %.1fs from %s", at_sec, video.name)
        return False
