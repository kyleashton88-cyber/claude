"""Run every check and build the report payload."""

from __future__ import annotations

import tempfile
from pathlib import Path

from .captions import caption_coverage_problems, caption_problems, parse_captions
from .media import (
    black_runs,
    extract_png,
    gray_frames,
    judge_loudness,
    longest_static,
    measure_loudness,
    visual_frames,
    visual_holds,
    media_info,
    sample_times,
    silent_gaps,
    speech_regions,
    technical_problems,
)
from .profiles import LOUDNESS_TARGET, LOUDNESS_TOLERANCE, TRUE_PEAK_MAX, Profile, length_ok
from .numbers import number_problems
from .textscan import find_brands, has_disclaimer, margin_hits, read_frame, tesseract_path

SUPERSEDES = (
    "course/skills/motion_picture/qa.py now points here and does not apply a 15-minute floor",
    "course/blueprint-rework/render_motion.py records length and does not exit on it",
)


def caption_gap_pixels(path: Path) -> int:
    """Bright pixels in the band just above the burned caption.

    Teaching ink ends by y=700. The caption starts at y=764. A chart line or
    a label in y=732–762 is sitting under the cue.
    """
    from PIL import Image

    frame = Image.open(path).convert("RGB")
    if frame.size[1] < 900:
        return 0
    crop = frame.crop((96, 732, frame.size[0] - 96, 762))
    return sum(1 for pixel in crop.get_flattened_data() if max(pixel) > 100)


def _palette_problems(path: Path) -> str:
    """Navy, cyan and white only. Amber, mint, teal and off-cyan blue fail."""
    import numpy as np
    from PIL import Image

    frame = np.asarray(Image.open(path).convert("RGB"))
    red = frame[:, :, 0].astype(np.int16)
    green = frame[:, :, 1].astype(np.int16)
    blue = frame[:, :, 2].astype(np.int16)
    peak = np.maximum(np.maximum(red, green), blue)
    floor = np.minimum(np.minimum(red, green), blue)
    sat = peak - floor
    amber = (sat > 70) & (red > 160) & (red > green + 20) & (blue < 100)
    # Mint and teal have more green than blue. Cyan keeps blue ahead, including on a soft edge.
    teal = (sat > 60) & (green > 150) & (blue > 90) & (red < 160) & (green > blue + 18)
    off_blue = (sat > 90) & (blue > 190) & (green * 100 < blue * 62) & (red < 90)
    count = int(amber.sum() + teal.sum() + off_blue.sum())
    if count > 800:
        return f"{count} pixels outside navy, cyan and white"
    return ""


def _elite_palette_problems(path: Path) -> str:
    """Elite navy #050A12, teal #14E0C8, white #FFFFFF, and muted #A0C4BE.

    Blueprint cyan, where blue leads green, fails. Amber, red, and magenta fail.
    A small antialias fringe and 4:2:0 chroma shift stay under the pixel budget.
    """
    import numpy as np
    from PIL import Image

    frame = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    red = frame[:, :, 0]
    green = frame[:, :, 1]
    blue = frame[:, :, 2]
    peak = np.maximum(np.maximum(red, green), blue)
    floor = np.minimum(np.minimum(red, green), blue)
    sat = peak - floor
    # Cyan / off-blue. Elite teal keeps green level with blue, or slightly ahead.
    cyan = (sat > 70) & (blue > green + 28) & (blue > 120) & (red < 140)
    warm = (sat > 70) & (red > green + 24) & (red > 110) & (blue + 10 < red)
    magenta = (sat > 70) & (red > 90) & (blue > 90) & (green + 36 < np.minimum(red, blue))
    lime = (sat > 80) & (green > blue + 48) & (green > 150) & (red < 100)
    count = int(cyan.sum() + warm.sum() + magenta.sum() + lime.sum())
    if count > 800:
        return (
            f"{count} pixels outside Elite navy #050A12, teal #14E0C8, "
            "white #FFFFFF and muted #A0C4BE"
        )
    return ""


def palette_problems(path: Path, profile_name: str) -> str:
    """Palette check for profiles that have one. Other profiles are not scored here."""
    if profile_name == "elite-25":
        return _elite_palette_problems(path)
    if profile_name == "blueprint":
        return _palette_problems(path)
    return ""


def elite_teal_pixels(path: Path) -> int:
    """Pixels near Elite teal #14E0C8. Used to confirm the accent is actually on the frame."""
    import numpy as np
    from PIL import Image

    frame = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    red = frame[:, :, 0]
    green = frame[:, :, 1]
    blue = frame[:, :, 2]
    near = (np.abs(red - 0x14) < 60) & (green > 140) & (blue > 110) & (np.abs(green - blue) < 55) & (red < 90)
    return int(near.sum())


def _length_window(profile: Profile) -> str:
    if profile.max_seconds is None:
        return f"{profile.min_seconds:.0f}s minimum, no upper limit"
    return f"{profile.min_seconds:.0f}s–{profile.max_seconds:.0f}s"


def beginner_term_problems(text: str) -> list[str]:
    """A BP-02 viewer who only knows BP-01 must hear each term defined first.

    "No order is sent from this lesson" is the fixed risk line. It is not the
    trading-order lesson, so it does not count as using the term early.
    """
    import re

    spoken = re.sub(r"\s+", " ", text or "")
    # Fixed lines from the approved script. They are not the lesson that teaches the term.
    for phrase in (
        r"no order is sent from this lesson\.?",
        r"so nobody can read it as an order\.?",
        r"you will fill in a seven-item checklist on paper\.?",
    ):
        spoken = re.sub(phrase, " ", spoken, flags=re.I)
    low = spoken.lower()
    terms = (
        ("order", "an order is"),
        ("fill", "a fill is"),
        # The signed line is "every fill is a swap", not "a swap is".
        ("swap", "is a swap"),
        ("exchange", "an exchange is"),
        ("wallet", "a wallet is"),
        ("api secret", "an api secret is"),
        ("bot", "a bot is"),
        ("base", "the base is"),
        ("quote", "the quote is"),
        ("deposit", "a deposit is"),
        ("journal", "a trading journal is"),
    )
    problems: list[str] = []
    for word, definition in terms:
        defined = low.find(definition)
        if defined < 0:
            problems.append(f"{word} is spoken without the definition {definition!r}")
            continue
        uses = list(re.finditer(rf"\b{re.escape(word)}\b", low))
        if uses and uses[0].start() < defined:
            problems.append(f"{word} is used before it is taught")
    return problems


def _check(name: str, problems: list[str], *, ok_detail: str) -> dict:
    if problems:
        return {"id": name, "result": "fail", "detail": " ".join(problems)}
    return {"id": name, "result": "pass", "detail": ok_detail}


def evaluate(
    master: Path,
    profile: Profile,
    *,
    captions: Path | None = None,
    transcript: Path | None = None,
    lesson: Path | None = None,
) -> dict:
    master = Path(master)
    checks: list[dict] = []
    if not master.is_file():
        checks.append({"id": "master", "result": "fail", "detail": f"master not found: {master}"})
        return _payload(master, profile, checks)

    info = media_info(master)
    duration = float(info["duration"])
    window = _length_window(profile)
    if length_ok(duration, profile):
        length_detail = f"{duration:.1f}s is inside {profile.label} ({window})"
        length_problems: list[str] = []
    else:
        length_detail = ""
        length_problems = [
            f"{duration:.1f}s is outside {profile.label} ({window}). "
            "Length follows the format profile. There is no 15-minute floor."
        ]
    checks.append(_check("length", length_problems, ok_detail=length_detail))

    integrated, true_peak, loud_error = measure_loudness(master)
    if loud_error:
        loud_problems = [loud_error]
        peak_problems = ["true peak was not measured because the loudness meter failed"]
    else:
        loud_problems, peak_problems = judge_loudness(integrated, true_peak)
    loud_ok = (
        f"integrated {integrated:.1f} LUFS, target {LOUDNESS_TARGET:.0f} ± {LOUDNESS_TOLERANCE:.0f}"
        if integrated is not None and not loud_problems
        else ""
    )
    peak_ok = (
        f"true peak {true_peak:.1f} dBTP, limit {TRUE_PEAK_MAX:.0f} dBTP"
        if true_peak is not None and not peak_problems
        else ""
    )
    checks.append(_check("loudness", loud_problems, ok_detail=loud_ok))
    checks.append(_check("true_peak", peak_problems, ok_detail=peak_ok))

    frames = gray_frames(master, fps=2)
    if profile.name == "blueprint":
        # The glow moves every frame, so a whole-frame diff reports 0.5s while
        # the card is still. Measure the card with captions and the lower third masked.
        picture = visual_frames(master, fps=1)
        holds = visual_holds(picture, fps=1, min_seconds=profile.max_hold_seconds)
        if holds:
            start, seconds = max(holds, key=lambda item: item[1])
            freeze = [
                f"static run {seconds:.0f}s from {start:.0f}s, captions ignored, limit {profile.max_hold_seconds:.0f}s"
            ]
            freeze_ok = ""
        else:
            freeze = []
            freeze_ok = f"no picture hold over {profile.max_hold_seconds:.0f}s once captions and the lower third are ignored"
    else:
        hold, hold_at = longest_static(frames, fps=2)
        if hold > profile.max_hold_seconds + 1e-6:
            freeze = [f"static frames run {hold:.1f}s from {hold_at:.1f}s, limit {profile.max_hold_seconds:.0f}s"]
            freeze_ok = ""
        else:
            freeze = []
            freeze_ok = f"longest static run {hold:.1f}s, limit {profile.max_hold_seconds:.0f}s"
    checks.append(_check("frozen", freeze, ok_detail=freeze_ok))

    if profile.name == "blueprint":
        picture = visual_frames(master, fps=1)
        holds = visual_holds(picture, fps=1)
        if holds:
            bits = [f"{length:.0f}s from {start:.0f}s" for start, length in holds[:6]]
            masked = [
                "same picture for 20s or more, captions ignored: " + ", ".join(bits)
            ]
            masked_ok = ""
        else:
            masked = []
            masked_ok = "no picture holds for 20s or more once captions and the lower third are ignored"
        checks.append(_check("masked_holds", masked, ok_detail=masked_ok))

    dark = [run for run in black_runs(frames, fps=2) if run[1] > profile.max_black_seconds]
    if dark:
        bits = [f"{length:.1f}s from {start:.1f}s" for start, length in dark]
        black_problems = [f"near-black gap {', '.join(bits)}, limit {profile.max_black_seconds:.1f}s"]
        black_ok = ""
    else:
        black_problems = []
        black_ok = f"no near-black run over {profile.max_black_seconds:.1f}s"
    checks.append(_check("black", black_problems, ok_detail=black_ok))

    gaps = silent_gaps(master, profile.max_silence_seconds) if info.get("audio") else ["no audio stream"]
    if gaps:
        silence_problems = [
            f"silence at least {profile.max_silence_seconds:.0f}s: " + " | ".join(gaps[:4])
        ]
        silence_ok = ""
    else:
        silence_problems = []
        silence_ok = f"no silence of {profile.max_silence_seconds:.0f}s or more"
    checks.append(_check("silence", silence_problems, ok_detail=silence_ok))

    tech = technical_problems(info, profile)
    video = info.get("video") or {}
    checks.append(
        _check(
            "resolution",
            tech["resolution"],
            ok_detail=f"{video.get('width')}x{video.get('height')}",
        )
    )
    checks.append(
        _check(
            "fps",
            tech["fps"],
            ok_detail=f"{video.get('fps', 0):.3f} fps",
        )
    )
    audio_codec = (info.get("audio") or {}).get("codec")
    checks.append(
        _check(
            "codec",
            tech["codec"],
            ok_detail=f"video {video.get('codec')}, audio {audio_codec}, {video.get('pix_fmt')}",
        )
    )

    caption_text = ""
    if captions is None or not Path(captions).is_file():
        checks.append(
            {
                "id": "captions",
                "result": "fail",
                "detail": "no caption file. Reading speed and line length were not skipped.",
            }
        )
    else:
        raw = Path(captions).read_text(encoding="utf-8")
        try:
            cues = parse_captions(raw)
        except ValueError as exc:
            cues = []
            problems = [str(exc)]
        else:
            problems = caption_problems(cues, profile)
            if info.get("audio") and cues:
                speech, voice_end = speech_regions(master, float(info.get("duration") or 0))
                problems.extend(caption_coverage_problems(cues, speech, voice_end))
        caption_text = "\n".join(cue.text for cue in cues) if cues else raw
        checks.append(
            _check(
                "captions",
                problems,
                ok_detail=(
                    f"{len(cues)} cues, at most {profile.max_caption_line} characters "
                    f"and {profile.max_caption_cps:.0f} per second"
                ),
            )
        )
        if "bp-02" in Path(master).name:
            taught = beginner_term_problems(caption_text)
            checks.append(
                _check(
                    "beginner_terms",
                    taught,
                    ok_detail="order, fill, swap, exchange, wallet, API secret, bot, base, quote, deposit and journal are defined before they are used",
                )
            )

    transcript_text = ""
    if transcript is not None and Path(transcript).is_file():
        transcript_text = Path(transcript).read_text(encoding="utf-8")

    ocr_text = ""
    margin_problems: list[str] = []
    palette_hits: list[str] = []
    gap_problems: list[str] = []
    ocr_error = None
    if tesseract_path() is None:
        ocr_error = (
            "tesseract is not installed. Brand, exchange-name, and safe-margin checks "
            "cannot run. They are not skipped."
        )
    else:
        with tempfile.TemporaryDirectory(prefix="quality-gate-") as tmp:
            folder = Path(tmp)
            for second in sample_times(duration):
                png = folder / f"f{int(second * 1000):07d}.png"
                extract_png(master, second, png)
                try:
                    text, boxes = read_frame(str(png))
                except RuntimeError as exc:
                    ocr_error = str(exc)
                    break
                ocr_text += "\n" + text
                if profile.name == "blueprint" and 8 <= second <= duration - 25:
                    ink = caption_gap_pixels(png)
                    if ink > 800:
                        gap_problems.append(
                            f"{second:.0f}s has {ink} bright pixels in the caption gap"
                        )
                width = video.get("width") or 0
                height = video.get("height") or 0
                hits = margin_hits(boxes, width, height, profile) if width and height else []
                if hits:
                    margin_problems.append(f"at {second:.1f}s: " + ", ".join(hits[:6]))
                if profile.name in {"blueprint", "elite-25"}:
                    colour = palette_problems(png, profile.name)
                    if colour:
                        palette_hits.append(f"at {second:.1f}s: {colour}")

    if ocr_error:
        checks.append({"id": "text_recognition", "result": "fail", "detail": ocr_error})
        checks.append({"id": "brands", "result": "fail", "detail": ocr_error})
        checks.append({"id": "safe_margins", "result": "fail", "detail": ocr_error})
    else:
        checks.append(
            {
                "id": "text_recognition",
                "result": "pass",
                "detail": "tesseract read the sampled frames",
            }
        )
        blob = "\n".join([caption_text, transcript_text, ocr_text])
        brands = find_brands(blob, allow=profile.allowed_brands)
        if brands:
            checks.append(
                {
                    "id": "brands",
                    "result": "fail",
                    "detail": "brand or exchange name: " + ", ".join(brands),
                }
            )
        else:
            if profile.allowed_brands:
                brand_detail = (
                    "no unapproved exchange or banned brand name; this profile allows "
                    + ", ".join(profile.allowed_brands)
                )
            else:
                brand_detail = "no exchange or banned brand name"
            checks.append({"id": "brands", "result": "pass", "detail": brand_detail})
        checks.append(
            _check(
                "safe_margins",
                margin_problems,
                ok_detail=f"sampled words sit inside the {profile.margin_frac:.0%} margin",
            )
        )
        if profile.name == "blueprint":
            checks.append(
                _check(
                    "palette",
                    palette_hits,
                    ok_detail="sampled frames stay navy, cyan and white",
                )
            )
        elif profile.name == "elite-25":
            checks.append(
                _check(
                    "palette",
                    palette_hits,
                    ok_detail="sampled frames stay Elite navy #050A12, teal #14E0C8, white #FFFFFF and muted #A0C4BE",
                )
            )

    disclaimer_blob = "\n".join([caption_text, transcript_text, ocr_text])
    if has_disclaimer(disclaimer_blob):
        checks.append(
            {
                "id": "disclaimer",
                "result": "pass",
                "detail": "found an education line that says not financial advice",
            }
        )
    else:
        checks.append(
            {
                "id": "disclaimer",
                "result": "fail",
                "detail": "disclaimer not found in captions, transcript, or on-screen text. Expected education plus 'not financial advice'.",
            }
        )

    figure_text = "\n".join([caption_text, transcript_text, ocr_text])
    figure_problems = number_problems(figure_text, lesson)
    checks.append(
        _check(
            "figures",
            figure_problems,
            ok_detail="on-screen figures match the lesson, and each one is labelled EXAMPLE",
        )
    )
    if profile.name == "blueprint":
        checks.append(
            _check(
                "caption_clearance",
                gap_problems,
                ok_detail="no teaching ink in the band above the burned caption",
            )
        )
    return _payload(master, profile, checks)


def _payload(master: Path, profile: Profile, checks: list[dict]) -> dict:
    failed = [item["id"] for item in checks if item["result"] != "pass"]
    return {
        "tool": "quality-gate",
        "result": "fail" if failed else "pass",
        "master": str(master),
        "format": profile.name,
        "format_label": profile.label,
        "length_window_seconds": [profile.min_seconds, profile.max_seconds],
        "length_rule": _length_window(profile),
        "loudness_target_lufs": LOUDNESS_TARGET,
        "loudness_tolerance_lu": LOUDNESS_TOLERANCE,
        "true_peak_max_dbtp": TRUE_PEAK_MAX,
        "failed": failed,
        "checks": checks,
        "supersedes": list(SUPERSEDES),
        "publishes": False,
    }
