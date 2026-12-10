"""Make the BP-05 to BP-11 illustration beats with ChatGPT's image model (OpenAI gpt-image-1).

Needs: OPENAI_API_KEY (environment, or v4/.env.local, which is gitignored) and
api.openai.com allowed in this workspace's network settings. No other image
generator is used.

  python3 gen_images.py 05 06 ... [--limit N] [--dry-run]

For each illustration beat in visuals-25nov/BP-NN/MANIFEST.md, writes
/home/claude/out/images/BP-NN/NNN.png at 1920x1080, then qa_illustrations.py
and a visual review decide which pass. Prompts are logged to v4/qa/prompts/.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from qa_illustrations import manifest_beats  # noqa: E402

OUT = Path("/home/claude/out/images")
STYLE = (
    "Flat vector explainer illustration for a beginner trading-education video. 16:9. Deep navy background "
    "(#070C16), cyan (#00D4FF) and white only. Clean, bold shapes, generous margins, one clear idea, centred. "
    "Use no more than four words of text in the picture, each word large and bold. No numbers, no prices, no dates, "
    "no logos, no coin or exchange logos, no brand names, no people's names, no charts with axis numbers, "
    "no arrows pointing up to money, no profit or income ideas, no slogans, no small print."
)


def key() -> str:
    k = os.environ.get("OPENAI_API_KEY")
    env = HERE / ".env.local"
    if not k and env.is_file():
        for line in env.read_text().splitlines():
            if line.startswith("OPENAI_API_KEY="):
                k = line.split("=", 1)[1].strip()
    if not k:
        raise SystemExit("OPENAI_API_KEY is not set. Add it to the environment or v4/.env.local (gitignored).")
    return k


def prompt_for(sentence: str) -> str:
    return f"{STYLE}\nShow this idea as a picture, without printing the sentence: \"{sentence}\""


def to_frame(png: bytes) -> Image.Image:
    im = Image.open(io.BytesIO(png)).convert("RGB")
    w, h = im.size
    target_h = int(w * 9 / 16)
    top = max(0, (h - target_h) // 2)
    return im.crop((0, top, w, top + target_h)).resize((1920, 1080), Image.Resampling.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("numbers", nargs="+")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    log_dir = HERE / "qa" / "prompts"
    log_dir.mkdir(parents=True, exist_ok=True)
    client = None
    if not args.dry_run:
        from openai import OpenAI
        client = OpenAI(api_key=key())
    made = 0
    for number in args.numbers:
        rows = [r for r in manifest_beats(number) if r["chatgpt"] == "yes"]
        prompts = {}
        for r in rows:
            dest = OUT / f"BP-{number}" / f"{r['n']:03d}.png"
            prompts[r["n"]] = prompt_for(r["sentence"])
            if args.dry_run or dest.is_file():
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            res = client.images.generate(model="gpt-image-1", prompt=prompts[r["n"]], size="1536x1024",
                                         quality="high", n=1)
            to_frame(base64.b64decode(res.data[0].b64_json)).save(dest)
            made += 1
            print(f"BP-{number} {r['n']:03d} made", flush=True)
            if args.limit and made >= args.limit:
                break
        (log_dir / f"BP-{number}.json").write_text(json.dumps(prompts, indent=1))
    print(f"made {made}")


if __name__ == "__main__":
    main()
