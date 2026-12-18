"""Voice BP-04 to BP-11 from the signed spoken scripts, word for word.

Source of truth: course/approved-scripts-25nov/BP-NN-APPROVED.md, the
"## Spoken script" section. Nothing is rewritten. Kokoro af_heart at speed
1.0 through the repo Speaker (calm-teacher preset, pitch 0, energy 1.0).

Output goes outside the repo (default /home/claude/out/bp-NN):
  voice.wav     24 kHz mono narration
  timing.json   every word with start and end, paragraph and sentence index

Audio and video files are never committed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
VOICE = ROOT / "skills/video-production/natural-voice"
for p in (ROOT / "skills/video-production", VOICE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from voice.align import phoneme_fallback  # noqa: E402
from voice.moods import KOKORO_BASE_WPM, kokoro_speed, mood  # noqa: E402
from voice.speak import Speaker  # noqa: E402

APPROVED = ROOT / "course/approved-scripts-25nov"
SENTENCE_GAP = 0.30
PARAGRAPH_GAP = 0.60
LEAD_IN = 0.80


def spoken_script(number: str) -> tuple[str, list[str]]:
    raw = (APPROVED / f"BP-{number}-APPROVED.md").read_text(encoding="utf-8")
    title = raw.splitlines()[0].lstrip("# ").strip()
    body = raw.split("## Spoken script", 1)[1]
    # Stop at the next level-2 heading if a later section exists.
    body = re.split(r"\n## ", body, maxsplit=1)[0]
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    return title, paras


def sentences(paragraph: str) -> list[str]:
    # The closing quote stays with its sentence; only the space is a split point.
    parts = re.split(r'(?:(?<=[.?!])|(?<=[.?!]["”]))\s+(?=[A-Z0-9"“])', paragraph.strip())
    return [p.strip() for p in parts if p.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("numbers", nargs="+")
    ap.add_argument("--out", default="/home/claude/out")
    args = ap.parse_args()
    speaker = Speaker(engine="kokoro", mood="calm-teacher")
    pace = KOKORO_BASE_WPM / mood("calm-teacher")["wpm"]
    speed = kokoro_speed("calm-teacher", pace)
    if mood("calm-teacher")["kokoro_voice"] != "af_heart" or abs(speed - 1.0) > 1e-6:
        raise SystemExit("voice must be Kokoro af_heart at speed 1.0")
    for number in args.numbers:
        t0 = time.time()
        title, paras = spoken_script(number)
        out = Path(args.out) / f"bp-{number}"
        out.mkdir(parents=True, exist_ok=True)
        sr = 24000
        pieces = [np.zeros(int(LEAD_IN * sr), dtype=np.float32)]
        clock = LEAD_IN
        words = []
        sents = []
        for pi, para in enumerate(paras):
            ss = sentences(para)
            for si, sent in enumerate(ss):
                audio, rate = speaker.say(sent, pace)
                audio = np.asarray(audio, dtype=np.float32)
                if rate != sr:
                    raise SystemExit(f"unexpected sample rate {rate}")
                dur = len(audio) / sr
                toks = sent.split()
                for w in phoneme_fallback(toks, dur, clock):
                    words.append({"w": w.text, "s": round(w.start, 3), "e": round(w.end, 3), "p": pi, "k": len(sents)})
                sents.append({"text": sent, "s": round(clock, 3), "e": round(clock + dur, 3), "p": pi})
                pieces.append(audio)
                clock += dur
                gap = PARAGRAPH_GAP if si == len(ss) - 1 else SENTENCE_GAP
                pieces.append(np.zeros(int(gap * sr), dtype=np.float32))
                clock += gap
            print(f"bp-{number} para {pi + 1}/{len(paras)} t={clock:.0f}s", flush=True)
        voice = np.concatenate(pieces)
        sf.write(str(out / "voice.wav"), voice, sr)
        spoken = " ".join(paras)
        joined = " ".join(w["w"] for w in words)
        if joined.split() != spoken.split():
            raise SystemExit(f"bp-{number}: timed words do not match the signed script")
        (out / "timing.json").write_text(json.dumps({
            "lesson": f"BP-{number}", "title": title, "voice": "kokoro af_heart", "speed": speed,
            "duration": round(len(voice) / sr, 3), "words": words, "sentences": sents,
            "paragraphs": paras, "word_count": len(spoken.split()),
        }, indent=1))
        print(f"bp-{number} done {len(voice) / sr:.1f}s audio in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
