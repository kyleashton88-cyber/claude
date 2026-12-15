"""Paint BP-01..03 over the locked audio. Captions are the master cues."""

from __future__ import annotations

import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import studio  # noqa: E402

FPS = 30


def load_cues(path: Path) -> list[tuple[float, float, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    cues: list[tuple[float, float, str]] = []
    index = 0
    while index < len(lines):
        text = lines[index].strip()
        if not text:
            index += 1
            continue
        end = index + 1
        while end < len(lines):
            nxt = lines[end].strip()
            if not nxt:
                break
            if SequenceMatcher(None, text, nxt).ratio() < 0.82:
                break
            if len(nxt) > len(text):
                text = nxt
            end += 1
        cues.append((index / 2.0, end / 2.0, text))
        index = end
    return cues


def duration_of(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    )
    return float(out.strip())


def render(lesson: str, master: Path, cues_path: Path, dest: Path) -> None:
    cues = load_cues(cues_path)
    speech_end = cues[-1][1] if cues else duration_of(master)
    film = duration_of(master)
    frames = int(film * FPS) + 2
    shot = {
        "lesson_id": lesson,
        "kind": "lesson",
        "chapter": "Lesson",
        "_abs_start": 0.0,
        "_film_seconds": film,
        "_film_words": [("End.", speech_end - 0.2, speech_end)],
        "word_times": [],
        "duration": film,
        "vo": "End.",
        "_pack_cues": cues,
    }
    silent = dest.with_suffix(".silent.mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-profile:v", "high",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            str(silent),
        ],
        stdin=subprocess.PIPE,
    )
    assert proc.stdin is not None
    for n in range(frames):
        local = n / FPS
        frame = studio.paint(shot, local, min(1.0, local / film))
        frame = studio._burn_caption(frame, shot, local)
        proc.stdin.write(frame.tobytes())
        if n and n % (FPS * 30) == 0:
            print(f"  {lesson} {n}/{frames}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f"encode failed {lesson}")
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent), "-i", str(master),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "copy",
            "-shortest", "-movflags", "+faststart",
            str(dest),
        ]
    )
    silent.unlink(missing_ok=True)
    print(f"WROTE {dest}", flush=True)


def main() -> None:
    which = sys.argv[1]
    spec = {
        "bp-01": ("bp-01-introduction", "bp-01.mp4", "bp01.txt"),
        "bp-02": ("bp-02-what-you-need", "bp-02.mp4", "bp02.txt"),
        "bp-03": ("bp-03-what-is-a-grid-bot", "bp-03.mp4", "bp03.txt"),
    }[which]
    lesson, master_name, cue_name = spec
    master = Path("/tmp/bp-pass16") / f"locked-{master_name}"
    # Render beside the locked masters, then replace them only after the gates pass.
    dest = Path("/tmp/bp-pass16") / master_name
    render(lesson, master, Path("/tmp/caps") / cue_name, dest)


if __name__ == "__main__":
    main()
