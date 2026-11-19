"""Block-diagram layout: explicit grid + deterministic layered auto layout."""

from __future__ import annotations

import math
from collections import defaultdict, deque

from .errors import LayoutError


def node_shape(node: dict) -> str:
    if node.get("shape"):
        return str(node["shape"])
    kind = str(node.get("kind", "")).lower()
    if kind == "decision":
        return "diamond"
    if kind in {"start", "end"}:
        return "rounded"
    if kind in {"io", "terminal"}:
        return "rounded"
    return "rect"


def auto_layers(nodes: list[dict], edges: list[dict]) -> tuple[dict[str, int], dict[str, int], list[str]]:
    warnings: list[str] = []
    ids = [str(n["id"]) for n in nodes]
    index = {node_id: i for i, node_id in enumerate(ids)}
    adj: dict[str, list[str]] = defaultdict(list)
    indeg = {node_id: 0 for node_id in ids}
    for edge in edges:
        a, b = str(edge.get("from")), str(edge.get("to"))
        if a not in index or b not in index or a == b:
            continue
        adj[a].append(b)
        indeg[b] += 1

    layers = {node_id: 0 for node_id in ids}
    queue = deque(sorted((node_id for node_id in ids if indeg[node_id] == 0), key=index.get))
    seen: list[str] = []
    while queue:
        node_id = queue.popleft()
        seen.append(node_id)
        for nxt in sorted(adj[node_id], key=index.get):
            layers[nxt] = max(layers[nxt], layers[node_id] + 1)
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)

    if len(seen) != len(ids):
        warnings.append("自动布局检测到环路；已按剩余节点顺序补层")
        max_layer = max(layers.values(), default=0) + 1
        for node_id in ids:
            if node_id not in seen:
                layers[node_id] = max_layer
                max_layer += 1

    return layers, {node_id: index[node_id] for node_id in ids}, warnings


def auto_layout(nodes: list[dict], edges: list[dict], *, column_width: int = 260, row_height: int = 125) -> dict:
    layers, order, warnings = auto_layers(nodes, edges)
    by_layer: dict[int, list[str]] = defaultdict(list)
    for node in nodes:
        node_id = str(node["id"])
        by_layer[layers[node_id]].append(node_id)

    predecessors: dict[str, list[str]] = defaultdict(list)
    successors: dict[str, list[str]] = defaultdict(list)
    for edge in edges:
        a, b = str(edge.get("from")), str(edge.get("to"))
        if a in layers and b in layers and a != b:
            predecessors[b].append(a)
            successors[a].append(b)

    for layer in sorted(by_layer):
        by_layer[layer].sort(key=order.get)

    # Two barycenter passes to reduce crossings; stable tie-break by source order.
    for _ in range(2):
        positions = {node_id: i for layer in by_layer for i, node_id in enumerate(by_layer[layer])}
        for layer in sorted(by_layer):
            if layer == 0:
                continue
            def bary(node_id: str) -> tuple[float, int]:
                values = [positions[p] for p in predecessors[node_id] if p in positions]
                return (sum(values) / len(values) if values else positions[node_id], order[node_id])
            by_layer[layer].sort(key=bary)
        positions = {node_id: i for layer in by_layer for i, node_id in enumerate(by_layer[layer])}
        for layer in sorted(by_layer, reverse=True):
            def bary2(node_id: str) -> tuple[float, int]:
                values = [positions[s] for s in successors[node_id] if s in positions]
                return (sum(values) / len(values) if values else positions[node_id], order[node_id])
            by_layer[layer].sort(key=bary2)

    cols = max(by_layer) + 1 if by_layer else 1
    rows = max((len(v) for v in by_layer.values()), default=1)
    return {
        "layers": layers,
        "by_layer": {k: list(v) for k, v in by_layer.items()},
        "columns": cols,
        "rows": rows,
        "column_width": column_width,
        "row_height": row_height,
        "warnings": warnings,
    }


def apply_auto_layout(block: dict) -> dict:
    nodes = block.get("nodes", [])
    edges = block.get("edges", [])
    auto = auto_layout(nodes, edges)
    for node in nodes:
        node_id = str(node["id"])
        auto_col = int(auto["layers"][node_id]) + 1
        layer_nodes = auto["by_layer"].get(auto["layers"][node_id], [])
        auto_row = layer_nodes.index(node_id) + 1 if node_id in layer_nodes else 1
        if node.get("col") is None:
            node["col"] = auto_col
        if node.get("row") is None:
            node["row"] = auto_row
    return auto


def _to_float(value, fallback: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def compute_grid(block: dict, style: dict, canvas: dict) -> dict:
    nodes = block.get("nodes", [])
    if not nodes:
        raise LayoutError("empty_block", "block.nodes 为空", field="block.nodes")
    if block.get("layout") == "auto":
        auto_info = apply_auto_layout(block)
    else:
        auto_info = None

    explicit_cols = block.get("columns")
    explicit_rows = block.get("rows")
    max_col = max((int(n.get("col", 1)) + int(n.get("colspan", 1)) - 1) for n in nodes)
    max_row = max((int(n.get("row", 1)) + int(n.get("rowspan", 1)) - 1) for n in nodes)

    if explicit_cols:
        columns = [float(v) for v in explicit_cols]
    else:
        columns = [240.0] * max_col
    if explicit_rows:
        rows = [float(v) for v in explicit_rows]
    else:
        rows = [125.0] * max_row
    while len(columns) < max_col:
        columns.append(columns[-1] if columns else 240.0)
    while len(rows) < max_row:
        rows.append(rows[-1] if rows else 125.0)

    gap_x = _to_float(block.get("gapX"), 80.0)
    gap_y = _to_float(block.get("gapY"), 80.0)
    margin = block.get("margin", {})
    left = _to_float(margin.get("left"), 80.0)
    right = _to_float(margin.get("right"), 80.0)
    top = _to_float(margin.get("top"), 100.0)
    bottom = _to_float(margin.get("bottom"), 100.0)

    total_w = sum(columns) + gap_x * (len(columns) - 1)
    total_h = sum(rows) + gap_y * (len(rows) - 1)
    width = max(float(canvas.get("width", 1600)), total_w + left + right)
    height = max(float(canvas.get("height", 900)), total_h + top + bottom)
    x0 = left + (width - left - right - total_w) / 2
    y0 = top + (height - top - bottom - total_h) / 2

    xs = [x0]
    for value in columns[:-1]:
        xs.append(xs[-1] + value + gap_x)
    ys = [y0]
    for value in rows[:-1]:
        ys.append(ys[-1] + value + gap_y)

    boxes: dict[str, tuple[float, float, float, float]] = {}
    for node in nodes:
        node_id = str(node["id"])
        col = int(node.get("col", 1)) - 1
        row = int(node.get("row", 1)) - 1
        colspan = max(1, int(node.get("colspan", 1)))
        rowspan = max(1, int(node.get("rowspan", 1)))
        if col < 0 or row < 0 or col >= len(columns) or row >= len(rows):
            raise LayoutError(
                "grid_out_of_range",
                f"节点 {node_id} 的 col/row 超出网格",
                target=node_id,
                field="col/row",
                suggestion="增大 columns/rows，或把 col/row 改回范围内",
            )
        x = xs[col]
        y = ys[row]
        w = sum(columns[col : col + colspan]) + gap_x * (colspan - 1)
        h = sum(rows[row : row + rowspan]) + gap_y * (rowspan - 1)
        boxes[node_id] = (x, y, w, h)

    return {
        "columns": columns,
        "rows": rows,
        "gapX": gap_x,
        "gapY": gap_y,
        "margin": {"left": left, "right": right, "top": top, "bottom": bottom},
        "width": width,
        "height": height,
        "boxes": boxes,
        "auto": auto_info,
    }


def group_boxes(block: dict, boxes: dict[str, tuple[float, float, float, float]], padding: float = 18) -> dict[str, tuple[float, float, float, float]]:
    out: dict[str, tuple[float, float, float, float]] = {}
    for group in block.get("groups", []):
        ids = [str(v) for v in group.get("nodes", [])]
        rects = [boxes[v] for v in ids if v in boxes]
        if not rects:
            continue
        x0 = min(r[0] for r in rects) - padding
        y0 = min(r[1] for r in rects) - padding
        x1 = max(r[0] + r[2] for r in rects) + padding
        y1 = max(r[1] + r[3] for r in rects) + padding
        out[str(group.get("id", f"group-{len(out)}"))] = (x0, y0, x1 - x0, y1 - y0)
    return out


def estimate_crossings(edges: list[dict], boxes: dict[str, tuple[float, float, float, float]]) -> int:
    """Cheap layer-order crossing estimate used in auto-layout advice."""
    count = 0
    for i, e1 in enumerate(edges):
        a1, b1 = boxes.get(str(e1.get("from"))), boxes.get(str(e1.get("to")))
        if not a1 or not b1:
            continue
        for e2 in edges[i + 1 :]:
            a2, b2 = boxes.get(str(e2.get("from"))), boxes.get(str(e2.get("to")))
            if not a2 or not b2:
                continue
            vertical = (b1[1] - a1[1]) * (b2[1] - a2[1])
            if vertical > 0:
                if (a1[0] - a2[0]) * (b1[0] - b2[0]) < 0:
                    count += 1
    return count
