"""Shared helpers for the drawers."""

from __future__ import annotations


def take_headline(canvas, params: dict, default: str) -> None:
    canvas.headline(str(params.get("headline") or default))


def sentence_case(text: str) -> str:
    words = [word for word in str(text).replace("_", " ").split() if word][:3]
    return " ".join(word[:1].upper() + word[1:].lower() for word in words)


def labels_or(params: dict, defaults: list[str]) -> list[str]:
    """Use the caller's labels when they were set. Defaults fill in only when they were not."""
    given = params.get("labels")
    source = list(given) if given else list(defaults)
    out: list[str] = []
    for item in source:
        label = sentence_case(item)
        if label and label not in out:
            out.append(label)
        if len(out) == 5:
            break
    if not given:
        return out[:5]
    for item in defaults:
        if len(out) >= 2:
            break
        label = sentence_case(item)
        if label and label not in out:
            out.append(label)
    return out[:5]


def fnum(params: dict, key: str, default: float) -> float:
    try:
        return float(params.get(key, default))
    except (TypeError, ValueError):
        return float(default)


def inum(params: dict, key: str, default: int) -> int:
    try:
        return int(params.get(key, default))
    except (TypeError, ValueError):
        return int(default)
