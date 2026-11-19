"""Circuit renderer built on the standard symbol library."""

from __future__ import annotations

import math

from . import svg
from .model import structure_summary
from .symbols import SYMBOLS, get_symbol, pin_point, symbol_svg, transform_anchor, transformed_bbox
from .text import measure


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _point_inside_shrunk(point: tuple[float, float], rect: tuple[float, float, float, float], margin: float = 2.0) -> bool:
    x, y, w, h = rect
    return x + margin < point[0] < x + w - margin and y + margin < point[1] < y + h - margin


def _segment_hits_rect(a: tuple[float, float], b: tuple[float, float], rect: tuple[float, float, float, float]) -> bool:
    length = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    count = max(1, int(length / 2))
    for i in range(count + 1):
        t = i / count
        point = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if _point_inside_shrunk(point, rect):
            return True
    return False


def _snap(points: list[list[float]], comps: list[dict], warnings: list[str], wire_id: str) -> tuple[list[tuple[float, float]], list[str]]:
    pins: list[tuple[str, str, tuple[float, float]]] = []
    for comp in comps:
        for pin in get_symbol(str(comp["type"])).get("pins", []):
            pins.append((str(comp["id"]), str(pin["name"]), pin_point(comp, pin)))
    out: list[tuple[float, float]] = [(float(p[0]), float(p[1])) for p in points]
    touched: list[str] = []
    for idx in {0, len(out) - 1}:
        point = out[idx]
        nearest = min(pins, key=lambda item: _dist(point, item[2]), default=None)
        if nearest is None:
            warnings.append(f"线 {wire_id} 端点没有可吸附的引脚")
            continue
        distance = _dist(point, nearest[2])
        if distance <= 2.0:
            out[idx] = nearest[2]
            touched.append(f"{nearest[0]}.{nearest[1]}")
        elif distance <= 6.0:
            out[idx] = nearest[2]
            touched.append(f"{nearest[0]}.{nearest[1]}")
            warnings.append(f"线 {wire_id} 端点吸附到 {nearest[0]}.{nearest[1]}，偏差 {distance:.1f}px（>2px）")
        else:
            warnings.append(f"线 {wire_id} 端点悬空，最近引脚 {nearest[0]}.{nearest[1]} 距离 {distance:.1f}px")
    return out, touched


def render_circuit(bp: dict, *, embed_font: bool = False) -> tuple[str, dict, list[str]]:
    meta = bp["meta"]
    style = meta["style"]
    canvas = meta.get("canvas", {})
    width, height = int(canvas.get("width", 1600)), int(canvas.get("height", 900))
    circuit = bp["circuit"]
    comps = circuit.get("components", [])
    wires = circuit.get("wires", [])
    warnings: list[str] = []

    for comp in comps:
        if comp["type"] not in SYMBOLS:
            raise KeyError(f"未知符号类型: {comp['type']}")

    bboxes = {str(c["id"]): transformed_bbox(c) for c in comps}
    pin_points: list[tuple[str, str, tuple[float, float]]] = []
    for comp in comps:
        for pin in get_symbol(str(comp["type"])).get("pins", []):
            pin_points.append((str(comp["id"]), str(pin["name"]), pin_point(comp, pin)))

    snapped: list[tuple[dict, list[tuple[float, float]], list[str]]] = []
    for wire in wires:
        points = [(float(p[0]), float(p[1])) for p in wire.get("points", [])]
        if len(points) < 2:
            warnings.append(f"线 {wire.get('id')} 少于两个点，已跳过")
            continue
        for a, b in zip(points, points[1:]):
            if abs(a[0] - b[0]) > 0.01 and abs(a[1] - b[1]) > 0.01:
                raise ValueError(f"线 {wire.get('id')} 有斜线段: {a} -> {b}")
        points, touched = _snap([[p[0], p[1]] for p in points], comps, warnings, str(wire.get("id", "")))
        snapped.append((wire, points, touched))
        for comp in comps:
            for a, b in zip(points, points[1:]):
                if _segment_hits_rect(a, b, bboxes[str(comp["id"])]):
                    raise ValueError(f"线 {wire.get('id')} 穿过 symbol {comp['id']} 的本体")

    # Pin connectivity and simple same-net checks.
    connected: dict[str, int] = {}
    for _, points, touched in snapped:
        for pin in touched:
            connected[pin] = connected.get(pin, 0) + 1
    for comp in comps:
        symbol = get_symbol(str(comp["type"]))
        for pin in symbol.get("pins", []):
            key = f"{comp['id']}.{pin['name']}"
            if connected.get(key, 0) == 0:
                warnings.append(f"引脚 {key} 未接线，请补线或标 NC")

    net_pins: dict[str, set[str]] = {}
    for wire, points, touched in snapped:
        net = str(wire.get("net", ""))
        if net:
            net_pins.setdefault(net, set()).update(touched)
    for net, pins in net_pins.items():
        if len(pins) < 2:
            warnings.append(f"net {net} 只连到 {len(pins)} 个引脚，检查是否漏线")

    # Auto-fit the physical circuit into the canvas while keeping the caption fixed.
    xs: list[float] = []
    ys: list[float] = []
    for bbox in bboxes.values():
        xs.extend([bbox[0], bbox[0] + bbox[2]])
        ys.extend([bbox[1], bbox[1] + bbox[3]])
    for _, points, _ in snapped:
        for point in points:
            xs.append(point[0])
            ys.append(point[1])
    for label in circuit.get("labels", []):
        lx, ly = float(label.get("x", 0)), float(label.get("y", 0))
        xs.extend([lx - 40, lx + 40])
        ys.extend([ly - 20, ly + 10])
    if xs and ys:
        content_w = max(20.0, max(xs) - min(xs))
        content_h = max(20.0, max(ys) - min(ys))
        avail_w = width - 160
        avail_h = height - 250
        scale = min(avail_w / content_w, avail_h / content_h, 1.4)
        scale = max(0.35, scale)
        tx = (width - content_w * scale) / 2 - min(xs) * scale
        ty = 110 + (height - 230 - content_h * scale) / 2 - min(ys) * scale
    else:
        scale, tx, ty = 1.0, 0.0, 0.0
    transform = f'translate({tx:.3f} {ty:.3f}) scale({scale:.6f})'

    desc = f"{meta.get('title', '')}：{len(comps)} 个元件，{len(wires)} 条导线，{len(circuit.get('junctions', []))} 个节点圆点。"
    parts: list[str] = [
        svg.root_open(width, height, meta.get("title", ""), desc, str(meta.get("id", "diagram"))),
        svg.style_block(style, embed_font=embed_font),
        svg.marker_defs(style),
        '<g id="layer-grid">',
        svg.rect(0, 0, width, height, fill=style["paper"], stroke="none", width=0),
        "</g>",
    ]

    parts.append(f'<g id="circuit-content" data-kind="circuit-content" transform="{transform}">')
    parts.append('<g id="layer-wires">')
    for wire, points, _ in snapped:
        d = " ".join([f"M {points[0][0]:.2f} {points[0][1]:.2f}"] + [f"L {x:.2f} {y:.2f}" for x, y in points[1:]])
        parts.append(
            svg.path(
                d,
                element_id=f"wire-{wire.get('id')}",
                data={"data-kind": "wire", "data-net": wire.get("net", "")},
                stroke=style["control"] if wire.get("net") in {"gnd", "GND"} else style["ink"],
                width=style["controlWidth"] if wire.get("net") in {"gnd", "GND"} else style["edgeWidth"],
                extra='vector-effect="non-scaling-stroke"',
            )
        )
    parts.append("</g>")

    parts.append('<g id="layer-components">')
    for comp in comps:
        comp_id = str(comp["id"])
        parts.append(
            svg.group_open(
                f"component-{comp_id}",
                cls="node",
                data={"data-kind": "component", "data-type": comp["type"], "data-ref": comp.get("ref", "")},
            )
        )
        parts.append(symbol_svg(comp, style))
        symbol = get_symbol(str(comp["type"]))
        ref = transform_anchor(comp, symbol.get("ref"))
        if ref and comp.get("ref"):
            x, y, anchor = ref
            parts.append(svg.text(str(comp["ref"]), x, y, size=14, family=style["font"], fill=style["ink"], anchor=anchor, bold=True))
        value = transform_anchor(comp, symbol.get("value"))
        if value and comp.get("value"):
            x, y, anchor = value
            parts.append(svg.text(str(comp["value"]), x, y, size=12, family=style["font"], fill=style["muted"], anchor=anchor))
        parts.append(svg.group_close())
    parts.append("</g>")

    parts.append('<g id="layer-junctions">')
    for index, point in enumerate(circuit.get("junctions", [])):
        parts.append(
            svg.circle(
                float(point[0]),
                float(point[1]),
                4.2,
                fill=style["ink"],
                data={"id": f"junction-{index + 1}", "data-kind": "junction"},
            )
        )
    parts.append("</g>")

    parts.append('<g id="layer-labels">')
    for index, label in enumerate(circuit.get("labels", [])):
        text = str(label.get("text", ""))
        if not text:
            continue
        parts.append(
            svg.text(
                text,
                float(label.get("x", 0)),
                float(label.get("y", 0)),
                size=float(label.get("size", 14)),
                family=style["mono"] if label.get("mono") else style["font"],
                fill=style["ink"] if label.get("color") != "muted" else style["muted"],
                anchor=str(label.get("anchor", "start")),
                mono=bool(label.get("mono")),
                element_id=f"label-{index + 1}",
            )
        )
    parts.append("</g>")
    parts.append("</g>")  # circuit-content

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
