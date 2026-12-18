#!/usr/bin/env python3
"""Short Elite kit check. Writes a ~15s clip outside the repo and exits 0 on success.

Checks Piper lessac, ffmpeg, the Elite teal palette, the Bybit/Pionex allowance,
and elite-25 registration. Confirms git status has no media files.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
QG = ROOT / "skills/video-production/quality-gate"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "skills/video-production"))
sys.path.insert(0, str(QG))

from gate.evaluate import elite_teal_pixels, palette_problems  # noqa: E402
from gate.media import longest_static  # noqa: E402
from gate.profiles import PROFILES, get_profile  # noqa: E402
from gate.textscan import find_brands  # noqa: E402

import numpy as np  # noqa: E402

import render as render_mod  # noqa: E402
import schema  # noqa: E402
import voice_lesson  # noqa: E402

OUT = Path("/home/claude/out/smoke-test")
MEDIA = (".mp4", ".mov", ".mkv", ".wav", ".mp3")


def fail(message: str) -> None:
    print(f"FAIL {message}", file=sys.stderr)
    raise SystemExit(1)


def check_profile() -> None:
    profile = get_profile("elite-25")
    if profile.name not in PROFILES:
        fail("elite-25 is not registered")
    if profile.min_seconds != 1440 or profile.max_seconds != 1560:
        fail(f"elite-25 window is {profile.min_seconds}–{profile.max_seconds}, expected 1440–1560")
    if profile.allowed_brands != ("bybit", "pionex"):
        fail(f"elite-25 allowance is {profile.allowed_brands}")
    if profile.palette != "#14E0C8 on #050A12":
        fail(f"elite-25 palette note is {profile.palette}")
    allowed = profile.allowed_brands
    if find_brands("Open Bybit, then Pionex.", allow=allowed):
        fail("Bybit and Pionex were blocked")
    blocked = find_brands("Open Bybit and Binance.", allow=allowed)
    if blocked != ["binance"]:
        fail(f"Binance beside Bybit returned {blocked}")
    if "okx" not in find_brands("Then OKX.", allow=allowed):
        fail("OKX was allowed")
    help_proc = subprocess.run(
        [sys.executable, str(QG / "cli.py"), "--help"],
        capture_output=True, text=True, check=True,
    )
    help_text = help_proc.stdout
    for needle in ("elite-25", "1440", "1560", "Bybit", "Pionex", "#14E0C8", "#050A12"):
        if needle not in help_text:
            fail(f"cli.py --help missing {needle}")
    formats = subprocess.run(
        [sys.executable, str(QG / "cli.py"), "formats"],
        capture_output=True, text=True, check=True,
    )
    line = next((row for row in formats.stdout.splitlines() if row.startswith("elite-25")), "")
    if "1440s" not in line or "1560s" not in line or "bybit" not in line or "pionex" not in line:
        fail(f"formats line is {line!r}")
    if "#14E0C8 on #050A12" not in line:
        fail(f"formats palette missing: {line}")
    print("PASS elite-25 profile, Bybit/Pionex allowance, cli help")


def check_schema() -> None:
    lesson = schema.load(schema.TEMPLATE)
    problems = schema.validate_lesson(lesson, full=False)
    if problems:
        fail("template structure: " + "; ".join(problems))
    full = schema.validate_lesson(lesson, full=True)
    if not any("3500" in item for item in full):
        fail(f"template --full should fail the word count, got {full}")
    raw = schema.SCHEMA_PATH.read_text(encoding="utf-8")
    json.loads(raw)
    for needle in ("cold_open", "branded_intro", "learning_goals", "recap_checklist", "outro", "bybit", "worked_example"):
        if needle not in raw:
            fail(f"schema missing {needle}")
    print("PASS lesson schema and template structure")


def check_voice_deterministic() -> voice_lesson.Lessac:
    speaker = voice_lesson.Lessac()
    if speaker.engine.voice_name != "lessac":
        fail("speaker is not lessac")
    first, rate_a = speaker.say("Elite sample.")
    second, rate_b = speaker.say("Elite sample.")
    if rate_a != rate_b or not np.array_equal(first, second):
        fail("Piper lessac was not deterministic at noise_scale 0")
    if rate_a < 16000 or len(first) < 1000:
        fail("Piper returned empty audio")
    print(f"PASS Piper lessac deterministic ({rate_a} Hz, {len(first)} samples)")
    return speaker


def smoke_lesson() -> dict:
    return {
        "id": "smoke",
        "title": "Elite Sample",
        "series": "Grid Bot Elite",
        "voice": {"engine": "piper", "voice": "lessac", "mood": "calm-teacher", "wpm": 148},
        "disclaimer": voice_lesson.DISCLAIMER,
        "sections": [
            {
                "id": "sample",
                "role": "chapter",
                "kind": "worked_example",
                "title": "Example Range",
                "exchange": "Bybit",
                "narration": (
                    "Elite sample. This chart is an example. "
                    "The teal line is the close, drawn as an example. "
                    "Bybit and Pionex are the exchanges in this walkthrough. "
                    "Educational content only, not financial advice."
                ),
                "visual": {
                    "type": "chart",
                    "title": "Example Range",
                    "badge": "EXAMPLE",
                    "points": [100, 97, 103, 96, 104, 98, 102, 95, 105, 99, 103, 97],
                    "chips": ["BYBIT", "PIONEX"],
                },
            }
        ],
    }


def extract_frame(master: Path, second: float, dest: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{second:.3f}", "-i", str(master), "-frames:v", "1", str(dest)],
        check=True,
    )


def gray_frames(master: Path) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(master), "-vf", "fps=2,scale=160:90", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    )
    frame = 160 * 90
    count = len(raw) // frame
    return np.frombuffer(raw[: count * frame], dtype=np.uint8).reshape(count, frame)


def check_git() -> None:
    proc = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True)
    bad = []
    for line in proc.stdout.splitlines():
        path = line[3:].strip().strip('"').lower()
        if path.endswith(MEDIA):
            bad.append(line)
    if bad:
        fail("git status contains media:\n" + "\n".join(bad))
    print("PASS git status has no mp4, mov, mkv, wav, or mp3 files")


def main() -> int:
    check_profile()
    check_schema()
    speaker = check_voice_deterministic()
    lesson = smoke_lesson()
    voice_lesson.speak_lesson(lesson, OUT, speaker)
    master = render_mod.render_lesson(lesson, OUT)
    if not master.is_file() or master.stat().st_size < 10000:
        fail(f"master missing or tiny: {master}")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name", "-of", "json", str(master)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    duration = float(info["format"]["duration"])
    kinds = {stream.get("codec_type") for stream in info.get("streams") or []}
    if kinds != {"video", "audio"} and not {"video", "audio"} <= kinds:
        fail(f"master streams are {kinds}")
    if not 8.0 <= duration <= 22.0:
        fail(f"duration {duration:.2f}s is outside the ~15s smoke window (8–22s)")
    captions = (OUT / "captions.vtt").read_text(encoding="utf-8")
    caption_blob = " ".join(captions.split())
    transcript = (OUT / "transcript.txt").read_text(encoding="utf-8")
    for needle in ("Bybit", "Pionex", "Educational content only, not financial advice."):
        if needle not in caption_blob:
            fail(f"captions missing {needle}")
        if needle not in transcript:
            fail(f"transcript missing {needle}")
    frame = OUT / "frame.png"
    extract_frame(master, duration * 0.45, frame)
    colour = palette_problems(frame, "elite-25")
    if colour:
        fail("palette " + colour)
    teal = elite_teal_pixels(frame)
    if teal < 500:
        fail(f"only {teal} Elite teal pixels on the sampled frame")
    hold, at = longest_static(gray_frames(master), fps=2)
    if hold > 8:
        fail(f"frozen run {hold:.1f}s from {at:.1f}s")
    check_git()
    print(
        f"PASS smoke master {master} duration {duration:.2f}s "
        f"teal_pixels {teal} longest_static {hold:.2f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
