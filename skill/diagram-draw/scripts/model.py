"""Blueprint loading, style merging, basic schema checks, and structure summaries."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

from .errors import SchemaError

DEFAULT_STYLE: dict = {
    "paper": "#ffffff",
    "ink": "#111111",
    "muted": "#555555",
    "wire": "#222222",
    "bus": "#1f4e79",
    "control": "#8b1a1a",
    "groupStroke": "#777777",
    "fill": "#ffffff",
    "strokeWidth": 2,
    "edgeWidth": 2,
    "busWidth": 5,
    "controlWidth": 2,
    "font": "Microsoft YaHei, Noto Sans SC, SimHei, sans-serif",
    "mono": "Consolas, Cascadia Mono, Microsoft YaHei, monospace",
    "fontSize": 32,
    "minFontSize": 12,
    "padding": 16,
    "nodeRadius": 0,
    "arrowSize": 9,
    "captionSize": 22,
    "sourceSize": 14,
    "titleSize": 26,
    "grid": False,
    "gridColor": "#eeeeee",
}

DEFAULT_PROFILE = {
    "name": "textbook",
    "style": DEFAULT_STYLE,
}


def deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise SchemaError("file_not_found", f"找不到蓝图文件: {path}", suggestion="检查 --blueprint 路径") from exc
    except json.JSONDecodeError as exc:
        raise SchemaError(
            "invalid_json",
            f"蓝图 JSON 语法错误: {exc.msg}",
            field=f"line {exc.lineno} column {exc.colno}",
            suggestion="用 JSON 校验器检查逗号、引号和括号",
        ) from exc


def load_profile(profile_dir: Path, name: str | None) -> dict:
    name = str(name or "textbook")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name) or name in {".", ".."}:
        raise SchemaError("bad_profile", f"style profile 名称不合法: {name}", field="meta.profile")
    path = profile_dir / f"{name}.json"
    if not path.exists():
        return {"name": "textbook", "style": DEFAULT_STYLE}
    data = load_json(path)
    return {"name": data.get("name", name), "style": data.get("style", {})}


def resolve_blueprint(bp: dict, profile_dir: Path) -> dict:
    bp = copy.deepcopy(bp)
    meta = bp.setdefault("meta", {})
    meta.setdefault("id", "diagram")
    meta.setdefault("title", "示意图")
    meta.setdefault("canvas", {"width": 1600, "height": 900})
    meta.setdefault("profile", "textbook")
    profile = load_profile(profile_dir, meta.get("profile"))
    style = deep_merge(DEFAULT_STYLE, profile.get("style", {}))
    style = deep_merge(style, meta.get("style", {}))
    meta["style"] = style
    meta["_profile_name"] = profile["name"]
    return bp


def diagram_kind(bp: dict) -> str:
    sections = [key for key in ("block", "timing", "circuit") if key in bp]
    if len(sections) != 1:
        raise SchemaError(
            "section_count",
            "蓝图必须且只能包含 block / timing / circuit 之一",
            field="block|timing|circuit",
            suggestion="删除多余 section，或拆成多个蓝图文件",
        )
    return sections[0]


def validate_basic(bp: dict) -> None:
    meta = bp.get("meta")
    if not isinstance(meta, dict):
        raise SchemaError("missing_meta", "缺少 meta 对象", field="meta")
    canvas = meta.get("canvas", {})
    if not isinstance(canvas, dict) or "width" not in canvas or "height" not in canvas:
        raise SchemaError("bad_canvas", "meta.canvas 需要 width/height", field="meta.canvas")
    if float(canvas["width"]) <= 0 or float(canvas["height"]) <= 0:
        raise SchemaError("bad_canvas", "画布宽高必须为正数", field="meta.canvas")
    kind = diagram_kind(bp)
    if kind == "block":
        block = bp["block"]
        nodes = block.get("nodes")
        edges = block.get("edges", [])
        if not isinstance(nodes, list) or not nodes:
            raise SchemaError("missing_nodes", "block.nodes 不能为空", field="block.nodes")
        ids = [str(n.get("id", "")) for n in nodes]
        if len(ids) != len(set(ids)):
            raise SchemaError("duplicate_id", "block.nodes 存在重复 id", field="block.nodes")
        for node in nodes:
            if not node.get("id") or node.get("label") is None:
                raise SchemaError("bad_node", "节点必须有 id 和 label", target=str(node.get("id")), field="block.nodes")
        edge_ids = [str(e.get("id", "")) for e in edges]
        if len(edge_ids) != len(set(edge_ids)):
            raise SchemaError("duplicate_id", "block.edges 存在重复 id", field="block.edges")
        for edge in edges:
            if edge.get("from") not in ids or edge.get("to") not in ids:
                raise SchemaError(
                    "edge_endpoint",
                    f"边 {edge.get('id')} 指向不存在的节点",
                    target=str(edge.get("id")),
                    field="from/to",
                    suggestion="检查节点 id 拼写，或先补节点",
                )
    elif kind == "timing":
        timing = bp["timing"]
        if not timing.get("signals"):
            raise SchemaError("missing_signals", "timing.signals 不能为空", field="timing.signals")
        for signal in timing["signals"]:
            if not signal.get("name") or not signal.get("kind"):
                raise SchemaError("bad_signal", "信号需要 name 和 kind", field="timing.signals")
    else:
        circuit = bp["circuit"]
        comps = circuit.get("components")
        if not isinstance(comps, list) or not comps:
            raise SchemaError("missing_components", "circuit.components 不能为空", field="circuit.components")
        ids = [str(c.get("id", "")) for c in comps]
        if len(ids) != len(set(ids)):
            raise SchemaError("duplicate_id", "circuit.components 存在重复 id", field="circuit.components")
        for comp in comps:
            if not comp.get("id") or not comp.get("type"):
                raise SchemaError("bad_component", "元件需要 id 和 type", field="circuit.components")
            if "x" not in comp or "y" not in comp:
                raise SchemaError("bad_component", "元件需要 x/y", target=str(comp.get("id")), field="circuit.components")


def slugify(value: str) -> str:
    out = re.sub(r"[^A-Za-z0-9_-]+", "-", str(value)).strip("-").lower()
    return out or "diagram"


def figure_slug(meta: dict) -> str:
    raw = str(meta.get("figureNo", "")).strip()
    if not raw:
        return ""
    numbers = re.findall(r"\d+", raw)
    if not numbers:
        return ""
    if len(numbers) >= 2:
        return f"fig{numbers[0]}-{numbers[1]}"
    return f"fig{numbers[0]}"


def file_stem(meta: dict) -> str:
    explicit = meta.get("fileStem")
    if explicit:
        return slugify(explicit)
    fig = figure_slug(meta)
    ident = slugify(meta.get("id", "diagram"))
    return f"{fig}-{ident}" if fig else ident


def all_texts(bp: dict) -> list[str]:
    texts: list[str] = []
    meta = bp.get("meta", {})
    for key in ("title", "caption", "source"):
        if meta.get(key):
            texts.append(str(meta[key]))
    if "block" in bp:
        for node in bp["block"].get("nodes", []):
            texts.append(str(node.get("label", "")))
            if node.get("sublabel"):
                texts.append(str(node["sublabel"]))
        for edge in bp["block"].get("edges", []):
            if edge.get("label"):
                texts.append(str(edge["label"]))
    elif "timing" in bp:
        for signal in bp["timing"].get("signals", []):
            texts.append(str(signal.get("name", "")))
            for segment in signal.get("segments", []):
                if segment.get("v") is not None:
                    texts.append(str(segment["v"]))
        for marker in bp["timing"].get("markers", []):
            if marker.get("label"):
                texts.append(str(marker["label"]))
    else:
        for comp in bp["circuit"].get("components", []):
            for key in ("ref", "value"):
                if comp.get(key):
                    texts.append(str(comp[key]))
        for label in bp["circuit"].get("labels", []):
            if label.get("text"):
                texts.append(str(label["text"]))
    return texts


def structure_summary(bp: dict) -> dict:
    kind = diagram_kind(bp)
    meta = bp.get("meta", {})
    summary: dict = {
        "diagram": kind,
        "subtype": meta.get("diagram", ""),
        "canvas": [meta.get("canvas", {}).get("width"), meta.get("canvas", {}).get("height")],
        "profile": meta.get("_profile_name", meta.get("profile", "textbook")),
        "texts": [t for t in all_texts(bp) if t],
    }
    if kind == "block":
        summary["layout"] = bp["block"].get("layout", "grid")
        summary["nodes"] = [
            {
                "id": n.get("id"),
                "label": n.get("label"),
                "sublabel": n.get("sublabel", ""),
                "col": n.get("col"),
                "row": n.get("row"),
                "colspan": n.get("colspan", 1),
                "rowspan": n.get("rowspan", 1),
                "shape": n.get("shape", "rect"),
            }
            for n in bp["block"].get("nodes", [])
        ]
        summary["edges"] = [
            {
                "id": e.get("id"),
                "from": e.get("from"),
                "to": e.get("to"),
                "arrow": e.get("arrow", "end"),
                "label": e.get("label", ""),
                "style": e.get("style", "solid"),
            }
            for e in bp["block"].get("edges", [])
        ]
        summary["groups"] = [
            {"id": g.get("id"), "label": g.get("label", ""), "nodes": g.get("nodes", [])}
            for g in bp["block"].get("groups", [])
        ]
    elif kind == "timing":
        summary["signals"] = [
            {"name": s.get("name"), "kind": s.get("kind"), "duration": bp["timing"].get("duration")}
            for s in bp["timing"].get("signals", [])
        ]
        summary["markers"] = [m.get("label", "") for m in bp["timing"].get("markers", [])]
    else:
        summary["components"] = [
            {
                "id": c.get("id"),
                "type": c.get("type"),
                "ref": c.get("ref", ""),
                "value": c.get("value", ""),
                "rot": c.get("rot", 0),
                "mirror": bool(c.get("mirror", False)),
            }
            for c in bp["circuit"].get("components", [])
        ]
        summary["wires"] = [{"id": w.get("id"), "net": w.get("net", ""), "points": w.get("points", [])} for w in bp["circuit"].get("wires", [])]
        summary["junctions"] = bp["circuit"].get("junctions", [])
    return summary
