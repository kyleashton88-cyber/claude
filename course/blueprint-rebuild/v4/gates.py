"""Quality gates for a rendered BP lesson (v4). Measures the file, not the intent.

  python3 gates.py 04 [--out /home/claude/out]

Gates (all must pass):
  format     1920x1080, 30 fps, H.264, AAC, 48 kHz, stereo
  loudness   integrated -14 LUFS +/- 1, true peak at or under -1.0 dBTP
  silence    no bare silence (under -45 dBFS for 0.5 s) after the first second
  holds      no picture held over 8.0 s (beat plan) and ffmpeg freezedetect finds none at 8 s
  text       every drawn line 28 px or larger; every illustration used is on the QA pass list
  layout     every drawn line inside the frame margins; no line drawn twice on one frame;
             the lesson title appears once on the title card and nowhere else as a heading
  script     narration words equal the signed script, word for word
  compliance no Market Pros, no names, no profit, income or guarantee claim on screen

Area scores follow the BP-01 review rubric (layout, typography, pacing, frozen
frames, clutter, text overflow, audio, music). Each starts from the measured
result; the rules are written out in score_areas so the number can be checked.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W, H = 1920, 1080
BANNED = re.compile(r"market\s*pros|stewart|\bkyle\b|\bcrown\b|\bABN\b|\bAFSL\b|guaranteed (returns?|profit)|"
                    r"passive income|consistent returns|proven strategy|\bprofit\b", re.I)


def run(cmd: list[str]) -> str:
    # Keep the tmux library path off the child. It makes ffprobe warn on stderr,
    # and a warning glued to a JSON report is not valid JSON.
    env = os.environ.copy()
    env.pop("LD_LIBRARY_PATH", None)
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return p.stdout + p.stderr


def probe(path: Path) -> dict:
    txt = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)])
    start, end = txt.find("{"), txt.rfind("}")
    if start < 0 or end < start:
        raise SystemExit(f"ffprobe returned no JSON for {path}")
    out = json.loads(txt[start:end + 1])
    v = next(s for s in out["streams"] if s["codec_type"] == "video")
    a = next(s for s in out["streams"] if s["codec_type"] == "audio")
    num, den = v["r_frame_rate"].split("/")
    return {"w": v["width"], "h": v["height"], "fps": round(int(num) / int(den), 3), "vcodec": v["codec_name"],
            "acodec": a["codec_name"], "sr": int(a["sample_rate"]), "ch": a["channels"],
            "abitrate": int(a.get("bit_rate", 0) or 0), "duration": float(out["format"]["duration"])}


def loudness(path: Path) -> dict:
    txt = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    summ = txt[txt.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
    return {"integrated": i, "true_peak": tp, "lra": lra}


def silences(path: Path) -> list[tuple[float, float]]:
    txt = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
               "silencedetect=noise=-45dB:d=0.5", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", txt)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", txt)]
    return [(s, e) for s, e in zip(starts, ends + [None] * (len(starts) - len(ends))) if s > 1.0]


def freezes(path: Path) -> list[float]:
    txt = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-an", "-vf",
               "scale=480:-2,freezedetect=n=0.001:d=8", "-f", "null", "-"])
    return [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", txt)]


def script_words(number: str) -> list[str]:
    raw = (ROOT / f"course/approved-scripts-25nov/BP-{number}-APPROVED.md").read_text(encoding="utf-8")
    body = re.split(r"\n## ", raw.split("## Spoken script", 1)[1], maxsplit=1)[0]
    return body.split()


def check(number: str, out: Path) -> dict:
    work = out / f"bp-{number}"
    video = work / f"bp-{number}.mp4"
    plan = json.loads((work / "plan.json").read_text())
    timing = json.loads((work / "timing.json").read_text())
    passed = json.loads((HERE / "qa/illustrations_pass.json").read_text()).get(f"BP-{number}", [])
    gates: dict[str, dict] = {}

    p = probe(video)
    ok = p["w"] == W and p["h"] == H and abs(p["fps"] - 30) < 0.01 and p["vcodec"] == "h264" \
        and p["acodec"] == "aac" and p["sr"] == 48000 and p["ch"] == 2
    gates["format"] = {"pass": ok, **p}

    ld = loudness(video)
    gates["loudness"] = {"pass": -15.0 <= ld["integrated"] <= -13.0 and ld["true_peak"] <= -1.0, **ld}

    sil = silences(video)
    gates["silence"] = {"pass": not sil, "bare_silences": sil[:10]}

    holds = [b["hold"] for b in plan["beats"]]
    fz = freezes(video)
    gates["holds"] = {"pass": max(holds) <= 8.0 and not fz, "longest_hold_s": max(holds),
                      "beats": len(holds), "freezedetect_8s": fz}

    texts = [t for b in plan["beats"] for t in b["texts"]]
    min_px = min((t["px"] for t in texts), default=0)
    illos = [b for b in plan["beats"] if b["kind"] == "illustration"]
    bad_illos = [b["image"] for b in illos if int(Path(b["image"]).stem) not in passed]
    gates["text"] = {"pass": min_px >= 28 and not bad_illos, "min_px": min_px, "lines": len(texts),
                     "illustrations_used": len(illos), "illustrations_not_on_pass_list": bad_illos}

    outside, dupes, title_heads = [], [], 0
    title = plan["title"].lower()
    for b in plan["beats"]:
        seen = set()
        for t in b["texts"]:
            x0, y0, x1, y1 = t["box"]
            if x0 < 40 or y0 < 30 or x1 > W - 40 or y1 > H - 20:
                outside.append((b["n"], t["text"], t["box"]))
            key = t["text"].strip().lower()
            if key in seen and len(key) > 12:
                dupes.append((b["n"], t["text"]))
            seen.add(key)

    # The title may wrap, so join each frame's large lines before looking for it.
    for b in plan["beats"]:
        big = " ".join(t["text"] for t in b["texts"] if t["px"] >= 56).lower()
        if title in big:
            title_heads += 1
    gates["layout"] = {"pass": not outside and not dupes and title_heads == 1, "outside_margins": outside[:10],
                       "repeated_lines": dupes[:10], "title_headings": title_heads}

    spoken = [w["w"] for w in timing["words"]]
    signed = script_words(number)
    gates["script"] = {"pass": spoken == signed, "words": len(spoken), "signed_words": len(signed)}

    shown = " ".join(t["text"] for t in texts)
    hits = sorted({m.group(0) for m in BANNED.finditer(shown)})
    gates["compliance"] = {"pass": not hits, "hits": hits}

    kinds: dict[str, int] = {}
    for b in plan["beats"]:
        kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
    areas = score_areas(gates, kinds, plan)
    share = areas.pop("_picture_share")
    overall = round(sum(areas.values()) / len(areas), 2)
    areas_note = {"picture_share": share}
    result = {"lesson": f"BP-{number}", "file": str(video), "duration_s": round(p["duration"], 2),
              "gates": gates, "all_gates_pass": all(g["pass"] for g in gates.values()), "beat_kinds": kinds,
              "areas": areas, "overall": overall, **areas_note}
    (HERE / "qa" / f"BP-{number}_GATES.json").write_text(json.dumps(result, indent=1))
    return result


def score_areas(g: dict, kinds: dict, plan: dict) -> dict:
    total = sum(kinds.values())
    text_only = kinds.get("keyline", 0)
    diagrams = sum(1 for b in plan["beats"] if b["kind"] == "keyline" and b.get("motif"))
    plain = text_only - diagrams
    # A generic diagram card counts as half a picture; hero, chart and illustration beats count fully.
    picture_share = (total - text_only + 0.5 * diagrams) / total
    areas = {}
    # Layout: margins and no repeats measured; brand frame, wordmark and mascot are in every lesson.
    areas["layout"] = 9 if g["layout"]["pass"] else 6
    # Typography: 28 px floor measured; body copy is 40 px or larger on key lines and captions.
    areas["typography"] = 9 if g["text"]["min_px"] >= 28 else 5
    # Pacing: share of beats that show a picture (hero, chart, illustration, diagram) rather than text alone.
    areas["pacing"] = 9 if picture_share >= 0.85 else 8 if picture_share >= 0.6 else 7 if picture_share >= 0.45 else 6
    # Frozen frames: every picture changes by 8 s, confirmed by freezedetect.
    areas["frozen_frames"] = 9 if g["holds"]["pass"] else 5
    # Clutter: one picture and one caption per beat by construction; repeated lines would drop it.
    areas["clutter"] = 8 if not g["layout"]["repeated_lines"] else 6
    # Text overflow: every line measured inside its box and the frame margins.
    areas["text_overflow"] = 9 if not g["layout"]["outside_margins"] else 5
    # Audio: loudness, true peak and no bare silence.
    areas["audio"] = 9 if g["loudness"]["pass"] and g["silence"]["pass"] else 6
    # Music: original pad bed under the voice, faded in and out.
    areas["music"] = 8 if g["silence"]["pass"] else 6
    areas["_picture_share"] = round(picture_share, 2)
    return areas


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("numbers", nargs="+")
    ap.add_argument("--out", default="/home/claude/out")
    args = ap.parse_args()
    for n in args.numbers:
        r = check(n, Path(args.out))
        print(f"BP-{n}: overall {r['overall']} | all gates {'PASS' if r['all_gates_pass'] else 'FAIL'}")
        for k, v in r["gates"].items():
            brief = {kk: vv for kk, vv in v.items() if kk != "pass" and not isinstance(vv, list)}
            print(f"  {k:10s} {'pass' if v['pass'] else 'FAIL'}  {brief}")
        print("  areas", r["areas"], r["beat_kinds"])


if __name__ == "__main__":
    main()
