"""Support, resistance, and a sideways path. One picture, one idea."""

from __future__ import annotations

from .common import labels_or, take_headline


def _path(canvas, left, right, upper, lower, kind: str) -> list[tuple[float, float]]:
    mid = (upper + lower) / 2
    span = (lower - upper) * 0.28
    points = []
    steps = 18
    for i in range(steps):
        t = i / (steps - 1)
        x = left + (right - left) * t
        wave = span if i % 2 == 0 else -span
        y = mid + wave * (0.35 + 0.65 * (0.5 - abs(t - 0.5)))
        if kind == "touch" and i == 11:
            y = lower - 4
        if kind == "leave" and t > 0.72:
            y = upper - (t - 0.72) * (lower - upper) * 1.6
        points.append((x, y))
    return points


def draw_range(canvas, params: dict) -> None:
    variant = params.get("variant", "inside")
    default = "THE RANGE"
    if variant == "leave" or params.get("stop"):
        default = "THE STOP" if params.get("stop") and variant != "leave" else "LEAVES THE BAND"
    take_headline(canvas, params, params.get("headline") or default)
    x, y, w, h = canvas.content_rect()
    canvas.glass(x, y, w, h)
    left, right = x + 70, x + w - 70
    t = canvas.theme
    stop = bool(params.get("stop") or variant == "stop")
    if stop:
        upper = y + h * 0.22
        lower = y + h * 0.58
        stop_y = y + h * 0.84
    else:
        upper = y + 78
        lower = y + h - 78
        stop_y = lower
    if stop:
        canvas.glow_line(left, stop_y, right, stop_y, t.danger, sw=t.s(2.6), dash="9 7")
    canvas.glow_line(left, upper, right, upper, t.accent, sw=t.s(2.2), dash="6 6")
    canvas.glow_line(left, lower, right, lower, t.accent, sw=t.s(2.2), dash="6 6")
    daily = variant == "close" or params.get("daily_close")
    kind = "leave" if variant == "leave" else ("touch" if variant == "touch" else "inside")
    pts = _path(canvas, left + 10, right - 10, upper, lower, kind)
    canvas.glow_polyline(pts, t.accent, sw=t.s(3))
    # Roles are pinned to the geometry. A shuffled label list cannot move them.
    if daily:
        mid = pts[len(pts) // 2]
        canvas.chip("Daily close", mid[0], mid[1] - t.s(28), anchor="middle")
        canvas.guides = {"path": mid[1], "upper": upper, "lower": lower}
    elif params.get("stop") or variant == "stop":
        canvas.chip("Upper", right - 24, upper - t.s(22), anchor="end")
        canvas.chip("Lower", left + 24, lower + t.s(26), anchor="start")
        canvas.chip("Stop", (left + right) / 2, stop_y - t.s(6), anchor="middle")
        canvas.guides = {"upper": upper, "lower": lower, "stop": stop_y, "path": (upper + lower) / 2}
    elif variant == "leave":
        canvas.chip("Upper", right - 24, upper - t.s(22), anchor="end")
        canvas.chip("Lower", left + 24, lower + t.s(26), anchor="start")
        canvas.chip("Out", pts[-2][0], pts[-2][1] - t.s(28), anchor="middle")
        canvas.guides = {"upper": upper, "lower": lower, "path": pts[-2][1]}
    else:
        names = labels_or(params, ["UPPER", "LOWER", "RANGE"])
        canvas.chip(names[0] if names[0].lower() not in {"lower", "stop"} else "Upper", right - 24, upper - t.s(22), anchor="end")
        if len(names) > 1:
            second = "Lower" if names[1].lower() in {"lower", "upper", "range", "inside"} else names[1]
            canvas.chip(second, left + 24, lower + t.s(26), anchor="start")
        if len(names) > 2 and names[2].lower() not in {"upper", "lower"}:
            canvas.chip(names[2], left + w * 0.42, (upper + lower) / 2)
        canvas.guides = {"upper": upper, "lower": lower, "path": (upper + lower) / 2}
    canvas.watermark(x + w / 2, (upper + lower) / 2)
    canvas.stamp_example()
