"""Length and frame rules per format.

Blueprint lessons are 10 to 15 minutes (Stewart, 16 Nov 2026).
The old 6-minute floor is retired. Length still comes from this profile.
"""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Profile:
    name: str
    label: str
    min_seconds: float
    max_seconds: float | None
    width: int
    height: int
    fps: float = 30.0
    max_hold_seconds: float = 8.0
    max_black_seconds: float = 0.5
    max_silence_seconds: float = 2.0
    max_caption_cps: float = 20.0
    max_caption_line: int = 42
    max_caption_lines: int = 2
    margin_frac: float = 0.04
    video_codec: str = "h264"
    audio_codec: str = "aac"
    # Empty means every exchange name in the brand list fails.
    allowed_brands: tuple[str, ...] = ()
    # Empty means this profile does not add a palette line to `formats`.
    palette: str = ""

PROFILES: dict[str, Profile] = {
    "blueprint": Profile(
        "blueprint",
        "Blueprint lesson",
        min_seconds=10 * 60,
        max_seconds=15 * 60,
        width=1920,
        height=1080,
        margin_frac=0.05,
    ),
    "elite": Profile(
        "elite",
        "Elite lesson",
        min_seconds=8 * 60,
        max_seconds=20 * 60,
        width=1920,
        height=1080,
    ),
    "market-check": Profile(
        "market-check",
        "Market Check",
        min_seconds=60,
        max_seconds=90,
        width=1920,
        height=1080,
    ),
    "explainer": Profile(
        "explainer",
        "Explainer",
        min_seconds=3 * 60,
        max_seconds=8 * 60,
        width=1920,
        height=1080,
    ),
    "interview": Profile(
        "interview",
        "Interview",
        min_seconds=8 * 60,
        max_seconds=25 * 60,
        width=1920,
        height=1080,
        max_hold_seconds=12.0,
    ),
    "short": Profile(
        "short",
        "Short",
        min_seconds=5.0,
        max_seconds=59.999,
        width=1080,
        height=1920,
        max_hold_seconds=5.0,
    ),
    # Grid Bot Elite advanced lessons. 24–26 minutes. Bybit and Pionex are
    # required walkthroughs; every other exchange name still fails.
    "elite-25": Profile(
        "elite-25",
        "Elite 25-minute",
        min_seconds=24 * 60,
        max_seconds=26 * 60,
        width=1920,
        height=1080,
        allowed_brands=("bybit", "pionex"),
        palette="#14E0C8 on #050A12",
    ),
}

ALIASES = {
    "blueprint-lesson": "blueprint",
    "elite-lesson": "elite",
    "elite25": "elite-25",
    "elite_25": "elite-25",
    "market_check": "market-check",
    "marketcheck": "market-check",
    "shorts": "short",
    "reel": "short",
    "reels": "short",
}


def get_profile(name: str, **overrides) -> Profile:
    key = ALIASES.get(name.strip().lower(), name.strip().lower())
    if key not in PROFILES:
        known = ", ".join(sorted(PROFILES))
        raise KeyError(f"unknown format {name!r}. Known formats: {known}")
    profile = PROFILES[key]
    if overrides:
        profile = replace(profile, **overrides)
    return profile


def length_ok(duration: float, profile: Profile) -> bool:
    if duration < profile.min_seconds:
        return False
    # None means the format has no upper length limit.
    if profile.max_seconds is None:
        return True
    return duration <= profile.max_seconds


# YouTube integrated-loudness target. The older music bed still aims at -16.
LOUDNESS_TARGET = -14.0
LOUDNESS_TOLERANCE = 1.0
TRUE_PEAK_MAX = -1.0
