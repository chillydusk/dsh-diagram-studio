#!/usr/bin/env python3
"""Spec builder and deterministic diagram doctor.

The doctor is intentionally conservative: it reports only facts that can be
derived from the blueprint and the layout engine.  It never guesses visual
intent and never mutates the blueprint.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from scripts.layout import compute_grid, estimate_crossings
    from scripts.model import load_json, resolve_blueprint
else:
    from .layout import compute_grid, estimate_crossings
    from .model import load_json, resolve_blueprint

ROOT = Path(__file__).resolve().parent.parent


def _int(value, default: int = 0) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def _nodes(bp: dict) -> list[dict]:
    block = bp.get("block") or {}
    return block.get("nodes") if isinstance(block.get("nodes"), list) else []


def _edges(bp: dict) -> list[dict]:
    block = bp.get("block") or {}
    return block.get("edges") if isinstance(block.get("edges"), list) else []


def _groups(bp: dict) -> list[dict]:
    block = bp.get("block") or {}
    return block.get("groups") if isinstance(block.get("groups"), list) else []


def build_spec(bp: dict) -> dict:
    meta = bp.get("meta") or {}
    nodes = _nodes(bp)
    edges = _edges(bp)
    groups = _groups(bp)
    node_ids = [str(node.get("id")) for node in nodes if node.get("id") is not None]
    return {
        "intent": str(meta.get("title") or meta.get("figureNo") or "未命名图"),
        "diagramType": str(meta.get("diagram") or ("block" if bp.get("block") else "timing" if bp.get("timing") else "circuit")),
        "mustNodes": node_ids,
        "mustEdges": [
            {"from": str(edge.get("from")), "to": str(edge.get("to"))}
            for edge in edges
            if edge.get("from") is not None and edge.get("to") is not None
        ],
        "groups": [
            {
                "id": str(group.get("id", f"group-{index}")),
                "label": str(group.get("label", "")),
                "members": [str(member) for member in group.get("nodes", [])],
            }
            for index, group in enumerate(groups)
        ],
        "constraints": {
            "direction": str((bp.get("block") or {}).get("direction") or "left-right"),
            "maxNodes": max(12, len(node_ids)),
            "maxEdgeCrossings": 0,
            "requireEdgeLabels": False,
        },
    }


def normalize_spec(spec: dict | None, bp: dict) -> dict:
    base = build_spec(bp)
    if not isinstance(spec, dict):
        return base
    out = dict(base)
    out.update(spec)
    out["mustNodes"] = [str(item) for item in spec.get("mustNodes", base["mustNodes"]) if str(item)]
    out["mustEdges"] = [
        {"from": str(item.get("from")), "to": str(item.get("to"))}
        for item in spec.get("mustEdges", base["mustEdges"])
        if isinstance(item, dict) and item.get("from") is not None and item.get("to") is not None
    ]
    out["groups"] = [
        {
            "id": str(item.get("id", f"group-{index}")),
            "label": str(item.get("label", "")),
            "members": [str(member) for member in item.get("members", [])],
        }
        for index, item in enumerate(spec.get("groups", base["groups"]))
        if isinstance(item, dict)
    ]
    out["constraints"] = {**base["constraints"], **spec.get("constraints", {})}
    return out


def check(bp: dict, *, use_layout: bool = True) -> dict:
    spec = bp.get("spec")
    spec_missing = not isinstance(spec, dict)
    spec = normalize_spec(spec, bp)
    nodes = _nodes(bp)
    edges = _edges(bp)
    groups = _groups(bp)
    node_ids = {str(node.get("id")) for node in nodes if node.get("id") is not None}
    edge_pairs = {(str(edge.get("from")), str(edge.get("to"))) for edge in edges}
    issues: list[dict] = []
    counter = 0

    def add(severity: str, kind: str, message: str, target: dict | None = None, hint: str = "") -> None:
        nonlocal counter
        counter += 1
        issues.append({
            "id": f"{kind}-{counter}",
            "severity": severity,
            "kind": kind,
            "message": message,
            "target": target or {},
            "hint": hint,
        })

    if spec_missing:
        add("info", "spec-missing", "还没有规格卡；建议先从当前图生成规格。", hint="生成规格后，体检会检查必填节点和连线。")

    for node_id in spec["mustNodes"]:
        if node_id not in node_ids:
            add("error", "missing-node", f"规格要求的节点不存在：{node_id}", {"type": "node", "id": node_id}, "在规格中移除，或把节点补进蓝图。")

    for pair in spec["mustEdges"]:
        if (pair["from"], pair["to"]) not in edge_pairs:
            add("error", "missing-edge", f"规格要求的连线不存在：{pair['from']} → {pair['to']}", {"type": "edge", "id": ""}, "补上这条连线，或从规格中移除。")

    for edge in edges:
        edge_id = str(edge.get("id", ""))
        for end in ("from", "to"):
            if str(edge.get(end)) not in node_ids:
                add("error", "bad-endpoint", f"边 {edge_id} 的 {end} 端点不存在：{edge.get(end)}", {"type": "edge", "id": edge_id}, "修正端点或删除这条边。")

    seen_pairs: dict[tuple[str, str], str] = {}
    for edge in edges:
        pair = (str(edge.get("from")), str(edge.get("to")))
        edge_id = str(edge.get("id", ""))
        if pair in seen_pairs:
            add("warn", "duplicate-edge", f"边 {seen_pairs[pair]} 和 {edge_id} 两端相同。", {"type": "edge", "id": edge_id}, "确认是否重复。")
        else:
            seen_pairs[pair] = edge_id

    connected = {str(edge.get("from")) for edge in edges} | {str(edge.get("to")) for edge in edges}
    for node in nodes:
        node_id = str(node.get("id", ""))
        if node_id and node_id not in connected:
            add("info", "orphan-node", f"节点 {node_id} 没有任何连线。", {"type": "node", "id": node_id}, "确认它是否应该独立存在。")

    group_ids = {str(group.get("id")) for group in groups}
    for group in spec["groups"]:
        if group["id"] not in group_ids:
            add("warn", "missing-group", f"规格要求的分组不存在：{group['id']}", {"type": "group", "id": group["id"]}, "补上分组或从规格中移除。")
        for member in group["members"]:
            if member not in node_ids:
                add("error", "bad-group-member", f"分组 {group['id']} 引用了不存在的节点：{member}", {"type": "node", "id": member}, "修正分组节点。")

    constraints = spec["constraints"]
    max_nodes = _int(constraints.get("maxNodes"), 0)
    if max_nodes and len(nodes) > max_nodes:
        add("warn", "too-many-nodes", f"节点数 {len(nodes)} 超过规格上限 {max_nodes}。", hint="考虑拆图或提高上限。")

    if constraints.get("requireEdgeLabels"):
        for edge in edges:
            if not str(edge.get("label") or "").strip():
                add("warn", "missing-edge-label", f"边 {edge.get('id', '')} 没有名称/标注。", {"type": "edge", "id": str(edge.get("id", ""))}, "给连线补一个名称。")

    canvas_width = 1600
    canvas_height = 900
    boxes: dict[str, tuple[float, float, float, float]] = {}
    crossings = 0
    if use_layout and bp.get("block"):
        meta = bp.get("meta") or {}
        canvas = meta.get("canvas") or {}
        canvas_width = int(canvas.get("width") or 1600)
        canvas_height = int(canvas.get("height") or 900)
        try:
            grid = compute_grid(bp["block"], meta.get("style") or {}, meta.get("canvas") or {})
            boxes = grid.get("boxes", {})
            crossings = estimate_crossings(edges, boxes)
            for node_id, box in boxes.items():
                x, y, w, h = box
                if x < 0 or y < 0 or x + w > grid.get("width", canvas_width) or y + h > grid.get("height", canvas_height):
                    add("warn", "out-of-bounds", f"节点 {node_id} 超出画布边界。", {"type": "node", "id": node_id}, "调整列/行、间距或画布比例。")
            ids = list(boxes)
            for index, left in enumerate(ids):
                a = boxes[left]
                for right in ids[index + 1:]:
                    b = boxes[right]
                    overlap_x = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
                    overlap_y = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                    if overlap_x > 2 and overlap_y > 2:
                        add("error", "overlap", f"节点 {left} 与 {right} 重叠。", {"type": "node", "id": left}, "调整列/行或间距。")
        except Exception as exc:  # layout is advice; never make the doctor unusable
            add("info", "layout-unavailable", f"布局检查暂时不可用：{exc}")
    max_crossings = _int(constraints.get("maxEdgeCrossings"), 0)
    if boxes and max_crossings >= 0 and crossings > max_crossings:
        add("warn", "edge-crossings", f"估算连线交叉 {crossings} 处，超过规格上限 {max_crossings}。", hint="调整列序/行序，或开启自动布局。")

    summary = {
        "error": sum(1 for issue in issues if issue["severity"] == "error"),
        "warn": sum(1 for issue in issues if issue["severity"] == "warn"),
        "info": sum(1 for issue in issues if issue["severity"] == "info"),
    }
    summary["total"] = len(issues)
    return {
        "spec": spec,
        "specMissing": spec_missing,
        "issues": issues,
        "summary": summary,
        "metrics": {"nodes": len(nodes), "edges": len(edges), "groups": len(groups), "crossings": crossings, "canvas": {"width": canvas_width, "height": canvas_height}},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--blueprint", required=True)
    parser.add_argument("--profile-dir", default=str(ROOT / "references" / "style-profiles"))
    parser.add_argument("--no-layout", action="store_true")
    args = parser.parse_args(argv)
    bp = resolve_blueprint(load_json(Path(args.blueprint)), Path(args.profile_dir))
    result = check(bp, use_layout=not args.no_layout)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
