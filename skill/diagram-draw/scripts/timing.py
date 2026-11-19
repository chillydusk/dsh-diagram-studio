"""Timing-diagram renderer: real clock steps, bit steps, bus segments, axis."""

from __future__ import annotations

from . import svg
from .model import structure_summary
from .text import measure


def _x(t: float, duration: float, x0: float, x1: float) -> float:
    return x0 + (float(t) / duration) * (x1 - x0)


def _clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _clock_points(duration: float, period: float, duty: float, y_high: float, y_low: float, x0: float, x1: float, start_high: bool = True) -> list[tuple[float, float]]:
    period = max(0.01, period)
    duty = _clip(duty, 0.05, 0.95)
    points: list[tuple[float, float]] = []
    t = 0.0
    high = start_high
    points.append((_x(0, duration, x0, x1), y_high if high else y_low))
    while t < duration:
        t_high = min(duration, t + period * (duty if high else (1 - duty)))
        points.append((_x(t_high, duration, x0, x1), y_high if high else y_low))
        high = not high
        if t_high >= duration:
            break
        points.append((_x(t_high, duration, x0, x1), y_high if high else y_low))
        t = t_high
    return points


def _bit_path(events: list[dict], duration: float, y_high: float, y_low: float, x0: float, x1: float) -> tuple[list[tuple[float, float]], list[str]]:
    warnings: list[str] = []
    clean: list[tuple[float, float]] = []
    for event in events:
        try:
            t, v = float(event["t"]), int(event.get("v", 0))
        except (KeyError, TypeError, ValueError):
            warnings.append(f"忽略非法 bit 事件: {event}")
            continue
        if t < 0:
            warnings.append(f"bit 事件 t={t} 小于 0，已截断")
            t = 0
        if t > duration:
            warnings.append(f"bit 事件 t={t} 超出 duration，已截断")
            t = duration
        clean.append((t, v))
    clean.sort(key=lambda item: item[0])
    if not clean:
        return [
            (_x(0, duration, x0, x1), y_low),
            (_x(duration, duration, x0, x1), y_low),
        ], warnings
    points: list[tuple[float, float]] = []
    value = 0
    last_t = 0.0
    for index, (t, v) in enumerate(clean):
        if index == 0 and t == 0:
            value = v
            points.append((_x(0, duration, x0, x1), y_high if value else y_low))
            last_t = t
            continue
        points.append((_x(last_t, duration, x0, x1), y_high if value else y_low))
        points.append((_x(t, duration, x0, x1), y_high if value else y_low))
        value = v
        points.append((_x(t, duration, x0, x1), y_high if value else y_low))
        last_t = t
    points.append((_x(last_t, duration, x0, x1), y_high if value else y_low))
    points.append((_x(duration, duration, x0, x1), y_high if value else y_low))
    return points, warnings


def render_timing(bp: dict, *, embed_font: bool = False) -> tuple[str, dict, list[str]]:
    meta = bp["meta"]
    style = meta["style"]
    timing = bp["timing"]
    canvas = meta.get("canvas", {})
    width, height = int(canvas.get("width", 1600)), int(canvas.get("height", 900))
    duration = float(timing.get("duration", 100))
    if duration <= 0:
        raise ValueError("timing.duration 必须大于 0")
    grid = float(timing.get("grid", 10))
    grid = grid if grid > 0 else 1.0
    warnings: list[str] = []

    x0, x1 = 240.0, width - 80.0
    top = 190.0
    axis_y = 760.0
    signals = timing.get("signals", [])
    n = max(1, len(signals))
    row_h = min(140.0, (axis_y - top - 40.0) / n)
    start_y = top + (axis_y - top - row_h * n) / 2

    parts: list[str] = [
        svg.root_open(width, height, meta.get("title", ""), f"{meta.get('title', '')}：时序图，{n} 个信号，{duration:g} {timing.get('unit', '')}", str(meta.get("id", "diagram"))),
        svg.style_block(style, embed_font=embed_font),
        svg.marker_defs(style),
        '<g id="layer-grid">',
        svg.rect(0, 0, width, height, fill=style["paper"], stroke="none", width=0),
    ]
    # Vertical time grid.
    t = grid
    while t < duration - 1e-9:
        gx = _x(t, duration, x0, x1)
        parts.append(
            f'<line x1="{gx:.2f}" y1="{top - 20:.2f}" x2="{gx:.2f}" y2="{axis_y:.2f}" '
            f'stroke="{style["gridColor"]}" stroke-width="1" stroke-dasharray="3 5"/>'
        )
        t += grid
    parts.append("</g>")

    parts.append('<g id="layer-axes">')
    parts.append(f'<line x1="{x0:.2f}" y1="{axis_y:.2f}" x2="{x1:.2f}" y2="{axis_y:.2f}" stroke="{style["ink"]}" stroke-width="1.5"/>')
    tick = 0.0
    label_step = grid * 2
    while tick <= duration + 1e-9:
        tx = _x(tick, duration, x0, x1)
        parts.append(f'<line x1="{tx:.2f}" y1="{axis_y:.2f}" x2="{tx:.2f}" y2="{axis_y + 8:.2f}" stroke="{style["ink"]}" stroke-width="1"/>')
        if tick == 0 or tick >= duration - 1e-9 or abs((tick / label_step) - round(tick / label_step)) < 1e-9:
            parts.append(
                svg.text(
                    f"{tick:g}",
                    tx,
                    axis_y + 26,
                    size=12,
                    family=style["mono"],
                    fill=style["muted"],
                    mono=True,
                )
            )
        tick += grid
    parts.append(
        svg.text(
            str(timing.get("unit", "")),
            x1 + 10,
            axis_y + 26,
            size=12,
            family=style["mono"],
            fill=style["muted"],
            anchor="start",
            mono=True,
        )
    )
    parts.append("</g>")

    parts.append('<g id="layer-signals">')
    for index, signal in enumerate(signals):
        cy = start_y + row_h * (index + 0.5)
        name = str(signal.get("name", f"S{index + 1}"))
        name_width = measure(name, 20, True)
        if name_width > 150:
            warnings.append(f"信号名 {name} 过长，可能与波形重叠")
        parts.append(
            svg.text(
                name,
                205,
                cy + 7,
                size=20,
                family=style["font"],
                fill=style["ink"],
                anchor="end",
                bold=True,
                element_id=f"signal-name-{index}",
            )
        )
        high, low = cy - 28, cy + 28
        kind = str(signal.get("kind", "bit"))
        if kind == "clock":
            points = _clock_points(
                duration,
                float(signal.get("period", 10)),
                float(signal.get("duty", 0.5)),
                high,
                low,
                x0,
                x1,
                bool(signal.get("startHigh", True)),
            )
            d = " ".join([f"M {points[0][0]:.2f} {points[0][1]:.2f}"] + [f"L {x:.2f} {y:.2f}" for x, y in points[1:]])
            parts.append(
                svg.path(
                    d,
                    element_id=f"wave-{index}",
                    data={"data-kind": "waveform", "data-signal": name, "data-wave": "clock"},
                    stroke=style["ink"],
                    width=2.2,
                )
            )
        elif kind == "bus":
            segments = sorted(signal.get("segments", []), key=lambda s: float(s.get("t", 0)))
            last_end = 0.0
            for si, segment in enumerate(segments):
                t1 = _clip(float(segment.get("t", 0)), 0, duration)
                t2 = _clip(float(segment.get("t2", t1)), 0, duration)
                if t2 <= t1:
                    warnings.append(f"总线 {name} 的段 {si} 的 t2 <= t，已跳过")
                    continue
                if t1 < last_end - 1e-9:
                    warnings.append(f"总线 {name} 的段 {si} 与上一段重叠")
                last_end = max(last_end, t2)
                px1, px2 = _x(t1, duration, x0, x1), _x(t2, duration, x0, x1)
                # Parallelogram with slanted ends.
                pts = [(px1 + 6, cy - 9), (px2, cy - 9), (px2 - 6, cy + 9), (px1, cy + 9)]
                pts_str = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
                parts.append(f'<polygon points="{pts_str}" fill="{style["paper"]}" stroke="{style["ink"]}" stroke-width="1.5"/>')
                label = str(segment.get("v", ""))
                if label:
                    if measure(label, 13, False) > max(12, px2 - px1 - 10):
                        warnings.append(f"总线 {name} 的段“{label}”文字可能超出段宽")
                    parts.append(
                        svg.text(
                            label,
                            (px1 + px2) / 2,
                            cy + 5,
                            size=13,
                            family=style["mono"],
                            fill=style["ink"],
                            mono=True,
                        )
                    )
        else:
            points, local_warnings = _bit_path(signal.get("events", []), duration, high, low, x0, x1)
            warnings.extend(f"{name}: {w}" for w in local_warnings)
            d = " ".join([f"M {points[0][0]:.2f} {points[0][1]:.2f}"] + [f"L {x:.2f} {y:.2f}" for x, y in points[1:]])
            parts.append(
                svg.path(
                    d,
                    element_id=f"wave-{index}",
                    data={"data-kind": "waveform", "data-signal": name, "data-wave": "bit"},
                    stroke=style["ink"],
                    width=2.2,
                )
            )
        parts.append(
            f'<line x1="{x0:.2f}" y1="{cy:.2f}" x2="{x0 - 8:.2f}" y2="{cy:.2f}" stroke="{style["ink"]}" stroke-width="1"/>'
        )
    parts.append("</g>")

    parts.append('<g id="layer-annotations">')
    marker_boxes: list[tuple[float, float, float, float]] = []
    for mi, marker in enumerate(timing.get("markers", [])):
        label = str(marker.get("label", ""))
        if "t1" in marker and "t2" in marker:
            t1, t2 = _clip(float(marker["t1"]), 0, duration), _clip(float(marker["t2"]), 0, duration)
            if t2 < t1:
                t1, t2 = t2, t1
            x_start, x_end = _x(t1, duration, x0, x1), _x(t2, duration, x0, x1)
            for tx in (x_start, x_end):
                parts.append(
                    f'<line x1="{tx:.2f}" y1="130" x2="{tx:.2f}" y2="{axis_y:.2f}" '
                    f'stroke="{style["control"]}" stroke-width="1.2" stroke-dasharray="5 5"/>'
                )
            parts.append(
                f'<path d="M {x_start:.2f} 124 L {x_end:.2f} 124" fill="none" stroke="{style["control"]}" '
                'stroke-width="1.2" marker-start="url(#arrow-ink)" marker-end="url(#arrow-ink)"/>'
            )
            mx = (x_start + x_end) / 2
            width_label = measure(label, 13, False) + 10
            box = (mx - width_label / 2, 102, width_label, 18)
        else:
            t = _clip(float(marker.get("t", 0)), 0, duration)
            mx = _x(t, duration, x0, x1)
            parts.append(
                f'<line x1="{mx:.2f}" y1="130" x2="{mx:.2f}" y2="{axis_y:.2f}" '
                f'stroke="{style["control"]}" stroke-width="1.2" stroke-dasharray="5 5"/>'
            )
            width_label = measure(label, 13, False) + 10
            box = (mx - width_label / 2, 102, width_label, 18)
        # Avoid marker-label collisions by lifting the label.
        bx, by, bw, bh = box
        while any(not (bx + bw <= ox or ox + ow <= bx or by + bh <= oy or oy + oh <= by) for ox, oy, ow, oh in marker_boxes):
            by -= 20
        marker_boxes.append((bx, by, bw, bh))
        parts.append(svg.group_open(f"marker-{mi}", cls="label", data={"data-kind": "marker", "data-label": label}))
        parts.append(svg.rect(bx, by, bw, bh, fill=style["paper"], stroke="none", width=0))
        parts.append(
            svg.text(
                label,
                bx + bw / 2,
                by + 14,
                size=13,
                family=style["font"],
                fill=style["control"],
                anchor="middle",
            )
        )
        parts.append(svg.group_close())
    parts.append("</g>")

    parts.append('<g id="layer-caption" class="caption">')
    caption = f"{meta.get('figureNo', '')}  {meta.get('caption', '')}".strip()
    if caption:
        parts.append(
            svg.text(
                caption,
                width / 2,
                height - 34,
                size=float(style.get("captionSize", 22)),
                family=style["font"],
                fill=style["ink"],
                anchor="middle",
            )
        )
    if meta.get("source"):
        parts.append(
            svg.text(
                str(meta["source"]),
                width / 2,
                height - 14,
                size=float(style.get("sourceSize", 14)),
                family=style["font"],
                fill=style["muted"],
                anchor="middle",
            )
        )
    parts.append("</g>")
    parts.append("</svg>")

    summary = structure_summary(bp)
    summary["warnings"] = warnings
    summary["canvas"] = [width, height]
    return "\n".join(parts) + "\n", summary, warnings
