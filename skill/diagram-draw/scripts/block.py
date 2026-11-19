"""Block / flowchart / hierarchy / topology renderer."""

from __future__ import annotations

from . import svg
from .layout import compute_grid, group_boxes, node_shape, estimate_crossings
from .model import structure_summary
from .routing import Route, count_crossings, crossing_advice, route_edge
from .text import TextBlock, baseline_for, fit_text, measure, metrics


def _fit_node_text(node: dict, w: float, h: float, style: dict, shape: str) -> TextBlock:
    max_size = int(node.get("fontSize", style.get("fontSize", 32)))
    min_size = int(node.get("minFontSize", style.get("minFontSize", 12)))
    if shape == "diamond":
        w *= 0.64
        h *= 0.56
    return fit_text(
        str(node.get("label", "")),
        w,
        h,
        max_size=max_size,
        min_size=min_size,
        sublabel=node.get("sublabel"),
        max_sub_size=node.get("subFontSize"),
        padding=float(style.get("padding", 16)),
    )


def _emit_text_block(
    parts: list[str],
    block: TextBlock,
    cx: float,
    cy: float,
    style: dict,
    id_prefix: str,
    *,
    fill: str | None = None,
) -> None:
    color = fill or style["ink"]
    y = cy - block.total_height / 2
    index = 0
    for line in block.lines:
        center = y + block.line_height / 2
        ascent, descent = metrics(block.size, True)
        baseline = baseline_for(center, ascent, descent)
        parts.append(
            svg.text(
                line,
                cx,
                baseline,
                size=block.size,
                family=style["font"],
                fill=color,
                bold=True,
                element_id=f"{id_prefix}-{index}",
                data={"data-line": line},
            )
        )
        y += block.line_height
        index += 1
    if block.sub_lines:
        y += block.gap
        for line in block.sub_lines:
            center = y + block.sub_height / 2
            ascent, descent = metrics(block.sub_size, False)
            baseline = baseline_for(center, ascent, descent)
            parts.append(
                svg.text(
                    line,
                    cx,
                    baseline,
                    size=block.sub_size,
                    family=style["font"],
                    fill=style["muted"],
                    bold=False,
                    element_id=f"{id_prefix}-{index}",
                    data={"data-line": line},
                )
            )
            y += block.sub_height
            index += 1


def _shape_svg(node: dict, rect: tuple[float, float, float, float], shape: str, style: dict) -> str:
    x, y, w, h = rect
    if shape == "diamond":
        return svg.polygon(
            [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)],
            fill=style["fill"],
            stroke=style["ink"],
            width=style["strokeWidth"],
        )
    rx = 0.0
    if shape == "rounded":
        rx = min(h / 2, 30)
    elif shape == "soft":
        rx = min(12, h / 2)
    else:
        rx = float(style.get("nodeRadius", 0))
    return svg.rect(x, y, w, h, fill=style["fill"], stroke=style["ink"], width=style["strokeWidth"], rx=rx)


def _label_rect(
    text: str,
    x: float,
    y: float,
    orientation: str,
    boxes: list[tuple[float, float, float, float]],
    placed: list[tuple[float, float, float, float]],
    canvas: tuple[float, float],
    *,
    size: float = 18,
) -> tuple[float, float, float, float] | None:
    width = measure(text, size, False) + 10
    height = size + 8
    candidates: list[tuple[float, float]] = []
    if orientation == "horizontal":
        offsets = [14, 30, 46, -30, -46]
        candidates += [(x - width / 2, y - off - height) for off in offsets if off > 0]
        candidates += [(x - width / 2, y + abs(off) + 4) for off in offsets if off < 0]
    else:
        candidates += [(x + 10, y - height / 2), (x - width - 10, y - height / 2)]
        candidates += [(x + 26, y - height / 2), (x - width - 26, y - height / 2)]

    def overlaps(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        return not (ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay)

    for rx, ry in candidates:
        if rx < 4 or ry < 4 or rx + width > canvas[0] - 4 or ry + height > canvas[1] - 4:
            continue
        rect = (rx, ry, width, height)
        if any(overlaps(rect, (bx - 2, by - 2, bw + 4, bh + 4)) for bx, by, bw, bh in boxes):
            continue
        if any(overlaps(rect, other) for other in placed):
            continue
        return rect
    return None


def render_block(bp: dict, *, embed_font: bool = False) -> tuple[str, dict, list[str]]:
    meta = bp["meta"]
    style = meta["style"]
    block = bp["block"]
    warnings: list[str] = []
    grid = compute_grid(block, style, meta.get("canvas", {}))
    width, height = int(grid["width"]), int(grid["height"])
    boxes = grid["boxes"]
    node_map = {str(n["id"]): n for n in block["nodes"]}
    if grid.get("auto"):
        warnings.extend(grid["auto"].get("warnings", []))
        if len(block["nodes"]) >= 12:
            warnings.append("节点数 ≥12；若成图拥挤，建议拆图或改用更少节点")

    groups = group_boxes(block, boxes)
    obstacles = list(boxes.values())

    routes: dict[str, Route] = {}
    for edge in block.get("edges", []):
        edge_id = str(edge["id"])
        if edge.get("points"):
            points = [(float(p[0]), float(p[1])) for p in edge["points"]]
            routes[edge_id] = Route(points, "manual", 0.0, max(0, len(points) - 2))
        else:
            route = route_edge(
                boxes[str(edge["from"])],
                boxes[str(edge["to"])],
                obstacles,
                (width, height),
                force_side=edge.get("routeSide"),
            )
            routes[edge_id] = route
            if route.warning:
                warnings.append(f"边 {edge_id}: {route.warning}")
    crossings, crossing_pairs = count_crossings(routes)
    warnings.extend(crossing_advice(crossings, len(block["nodes"])))
    if crossings:
        for a, b in crossing_pairs[:4]:
            warnings.append(f"交叉: {a} × {b}")

    desc = (
        f"{meta.get('title', '')}：{len(block['nodes'])} 个图元，"
        f"{len(block.get('edges', []))} 条连线；布局 {block.get('layout', 'grid')}。"
    )
    parts: list[str] = [
        svg.root_open(width, height, meta.get("title", ""), desc, str(meta.get("id", "diagram"))),
        svg.style_block(style, embed_font=embed_font),
        svg.marker_defs(style),
        '<g id="layer-grid">',
        svg.rect(0, 0, width, height, fill=style["paper"], stroke="none", width=0),
    ]
    if style.get("grid"):
        step = 40
        for gx in range(step, width, step):
            parts.append(
                f'<line x1="{gx}" y1="0" x2="{gx}" y2="{height}" stroke="{style["gridColor"]}" stroke-width="1"/>'
            )
        for gy in range(step, height, step):
            parts.append(
                f'<line x1="0" y1="{gy}" x2="{width}" y2="{gy}" stroke="{style["gridColor"]}" stroke-width="1"/>'
            )
    parts.append("</g>")

    parts.append('<g id="layer-groups">')
    for group in block.get("groups", []):
        gid = str(group.get("id", "group"))
        if gid not in groups:
            continue
        gx, gy, gw, gh = groups[gid]
        parts.append(svg.group_open(f"group-{gid}", cls="group", data={"data-kind": "group", "data-label": group.get("label", "")}))
        parts.append(svg.rect(gx, gy, gw, gh, fill="none", stroke=style["groupStroke"], width=1.5, rx=0, extra=' stroke-dasharray="8 6"'))
        if group.get("label"):
            parts.append(
                svg.text(
                    str(group["label"]),
                    gx + 4,
                    gy - 8,
                    size=15,
                    family=style["font"],
                    fill=style["muted"],
                    anchor="start",
                )
            )
        parts.append(svg.group_close())
    parts.append("</g>")

    parts.append('<g id="layer-edges">')
    for edge in block.get("edges", []):
        edge_id = str(edge["id"])
        route = routes[edge_id]
        arrow = str(edge.get("arrow", "end"))
        d = " ".join(
            [f"M {route.points[0][0]:.2f} {route.points[0][1]:.2f}"]
            + [f"L {x:.2f} {y:.2f}" for x, y in route.points[1:]]
        )
        parts.append(
            svg.path(
                d,
                cls="edge",
                fill="none",
                stroke=style["ink"],
                width=style["edgeWidth"],
                marker_start=arrow in {"both", "start"},
                marker_end=arrow in {"both", "end"},
                element_id=f"edge-{edge_id}",
                data={
                    "data-from": edge["from"],
                    "data-to": edge["to"],
                    "data-arrow": arrow,
                    "data-net": edge.get("label", ""),
                },
                dashed=str(edge.get("style", "solid")) == "dashed",
            )
        )
    parts.append("</g>")

    parts.append('<g id="layer-nodes">')
    for node in block["nodes"]:
        node_id = str(node["id"])
        x, y, w, h = boxes[node_id]
        shape = node_shape(node)
        text = _fit_node_text(node, w, h, style, shape)
        if text.overflow:
            warnings.append(f"节点 {node_id} 文字在最小字号下仍可能溢出：{node.get('label')}")
        parts.append(
            svg.group_open(
                f"node-{node_id}",
                cls="node",
                data={
                    "data-kind": "node",
                    "data-label": node.get("label", ""),
                    "data-shape": shape,
                    "data-col": node.get("col", ""),
                    "data-row": node.get("row", ""),
                },
            )
        )
        parts.append(_shape_svg(node, (x, y, w, h), shape, style))
        cx, cy = x + w / 2, y + h / 2
        _emit_text_block(parts, text, cx, cy, style, f"text-{node_id}")
        parts.append(svg.group_close())
    parts.append("</g>")

    parts.append('<g id="layer-annotations">')
    label_boxes: list[tuple[float, float, float, float]] = []
    for edge in block.get("edges", []):
        if not edge.get("label"):
            continue
        edge_id = str(edge["id"])
        route = routes[edge_id]
        segs = list(zip(route.points, route.points[1:]))
        if not segs:
            continue
        a, b = max(segs, key=lambda seg: abs(seg[0][0] - seg[1][0]) + abs(seg[0][1] - seg[1][1]))
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        orientation = "horizontal" if abs(a[1] - b[1]) < 0.01 else "vertical"
        rect = _label_rect(str(edge["label"]), mx, my, orientation, list(boxes.values()), label_boxes, (width, height))
        if rect is None:
            rect = (mx - 30, my - 28, 60, 22)
            warnings.append(f"边 {edge_id} 的标签可能压到图元或其它标签：{edge['label']}")
        label_boxes.append(rect)
        rx, ry, rw, rh = rect
        parts.append(svg.group_open(f"label-{edge_id}", cls="label", data={"data-kind": "edge-label", "data-for": edge_id}))
        parts.append(svg.rect(rx, ry, rw, rh, fill=style["paper"], stroke="none", width=0))
        parts.append(
            svg.text(
                str(edge["label"]),
                rx + rw / 2,
                ry + rh / 2 + 6,
                size=18,
                family=style["font"],
                fill=style["ink"],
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
    summary["crossings"] = crossings
    summary["warnings"] = warnings
    summary["canvas"] = [width, height]
    summary["estimatedCrossings"] = estimate_crossings(block.get("edges", []), boxes)
    return "\n".join(parts) + "\n", summary, warnings
