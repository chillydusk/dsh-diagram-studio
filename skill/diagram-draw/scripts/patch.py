#!/usr/bin/env python3
"""Patch a blueprint locally and optionally re-render it.

Only the blueprint is edited.  The renderer then re-renders all geometry, so
unchanged nodes keep their ids, labels, sizes and positions.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from scripts.errors import PatchError
    from scripts.model import load_json, validate_basic
else:
    from .errors import PatchError
    from .model import load_json, validate_basic


def _node_list(bp: dict) -> list[dict]:
    if "block" not in bp:
        raise PatchError("not_block", "当前 patch 只支持 block 图元的节点操作", suggestion="电路图请直接改 circuit.components")
    return bp["block"].setdefault("nodes", [])


def _find_node(bp: dict, node_id: str) -> dict:
    for node in _node_list(bp):
        if str(node.get("id")) == node_id:
            return node
    raise PatchError("node_missing", f"找不到节点: {node_id}", target=node_id, suggestion="先检查蓝图里的 node id")


def _find_edge(bp: dict, edge_id: str) -> dict:
    if "block" not in bp:
        raise PatchError("not_block", "当前 patch 只支持 block 图元的边操作")
    for edge in bp["block"].setdefault("edges", []):
        if str(edge.get("id")) == edge_id:
            return edge
    raise PatchError("edge_missing", f"找不到边: {edge_id}", target=edge_id, suggestion="先检查蓝图里的 edge id")


def _values_equal(a, b) -> bool:
    return json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(b, ensure_ascii=False, sort_keys=True)


def apply_patch(bp: dict, op: str, **kwargs) -> tuple[dict, list[str]]:
    bp = copy.deepcopy(bp)
    changes: list[str] = []

    if op == "set_label":
        node_id = kwargs["id"]
        value = str(kwargs["value"])
        node = _find_node(bp, node_id)
        old = node.get("label")
        if old == value:
            changes.append(f"节点 {node_id}: 无变化")
        else:
            node["label"] = value
            changes.append(f"节点 {node_id}: label “{old}” → “{value}”")

    elif op == "add_node":
        node = copy.deepcopy(kwargs["node"])
        if not node.get("id"):
            raise PatchError("bad_node", "add_node 缺少 id", field="--node")
        nodes = _node_list(bp)
        if any(str(n.get("id")) == str(node["id"]) for n in nodes):
            raise PatchError("duplicate_id", f"节点 id 已存在: {node['id']}", target=str(node["id"]))
        nodes.append(node)
        changes.append(f"新增节点 {node['id']}: {node.get('label', '')}")

    elif op == "remove_node":
        node_id = kwargs["id"]
        nodes = _node_list(bp)
        target = _find_node(bp, node_id)
        nodes.remove(target)
        edges = bp["block"].setdefault("edges", [])
        before = len(edges)
        bp["block"]["edges"] = [e for e in edges if str(e.get("from")) != node_id and str(e.get("to")) != node_id]
        removed_edges = before - len(bp["block"]["edges"])
        for group in bp["block"].get("groups", []):
            group["nodes"] = [n for n in group.get("nodes", []) if str(n) != node_id]
        changes.append(f"删除节点 {node_id}: {target.get('label', '')}；连带删除 {removed_edges} 条边")

    elif op == "move_node":
        node_id = kwargs["id"]
        node = _find_node(bp, node_id)
        if "col" in kwargs and kwargs["col"] is not None:
            old = node.get("col")
            node["col"] = int(kwargs["col"])
            changes.append(f"节点 {node_id}: col {old} → {node['col']}")
        if "row" in kwargs and kwargs["row"] is not None:
            old = node.get("row")
            node["row"] = int(kwargs["row"])
            changes.append(f"节点 {node_id}: row {old} → {node['row']}")
        if "x" in kwargs and kwargs["x"] is not None:
            old = node.get("x")
            node["x"] = float(kwargs["x"])
            changes.append(f"节点 {node_id}: x {old} → {node['x']}")
        if "y" in kwargs and kwargs["y"] is not None:
            old = node.get("y")
            node["y"] = float(kwargs["y"])
            changes.append(f"节点 {node_id}: y {old} → {node['y']}")

    elif op == "set_edge":
        edge_id = kwargs["id"]
        edge = _find_edge(bp, edge_id)
        fields = ("from", "to", "arrow", "label", "style", "points")
        for field in fields:
            value = kwargs.get(field)
            if value is None:
                continue
            if field == "points" and isinstance(value, str):
                value = json.loads(value)
            old = edge.get(field)
            if _values_equal(old, value):
                continue
            edge[field] = value
            changes.append(f"边 {edge_id}: {field} {old!r} → {value!r}")

    elif op == "set_global":
        payload = kwargs.get("json") or {}
        if isinstance(payload, str):
            payload = json.loads(payload)
        if not isinstance(payload, dict):
            raise PatchError("bad_global", "--json 必须是对象", field="--json")
        meta = bp.setdefault("meta", {})
        block = bp.setdefault("block", {})
        if isinstance(payload.get("canvas"), dict):
            old = meta.get("canvas")
            meta["canvas"] = {**meta.get("canvas", {}), **payload["canvas"]}
            changes.append(f"画布: {old} → {meta['canvas']}")
        if payload.get("profile"):
            profile = str(payload["profile"])
            if not re.fullmatch(r"[A-Za-z0-9._-]+", profile) or profile in {".", ".."}:
                raise PatchError("bad_profile", "style profile 名称不合法", field="--json")
            old = meta.get("profile")
            meta["profile"] = profile
            changes.append(f"style profile: {old} → {meta['profile']}")
        if payload.get("layout"):
            old = block.get("layout", "grid")
            block["layout"] = str(payload["layout"])
            changes.append(f"布局: {old} → {block['layout']}")
        for key in ("columns", "rows"):
            if payload.get(key):
                values = [float(value) for value in payload[key]]
                old = block.get(key)
                block[key] = values
                changes.append(f"{key}: {old} → {values}")
        for key in ("gapX", "gapY"):
            if payload.get(key) is not None:
                old = block.get(key)
                block[key] = float(payload[key])
                changes.append(f"{key}: {old} → {block[key]}")
        if isinstance(payload.get("margin"), dict):
            old = block.get("margin")
            block["margin"] = {**block.get("margin", {}), **payload["margin"]}
            changes.append(f"margin: {old} → {block['margin']}")
        if isinstance(payload.get("style"), dict):
            old = meta.get("style", {})
            meta["style"] = {**old, **payload["style"]}
            changes.append(f"style: {payload['style']}")

    elif op == "set_spec":
        payload = kwargs.get("json") or {}
        if isinstance(payload, str):
            payload = json.loads(payload)
        if not isinstance(payload, dict):
            raise PatchError("bad_spec", "--json 必须是对象", field="--json")
        bp["spec"] = {**bp.get("spec", {}), **payload}
        changes.append("规格更新")

    elif op == "add_group":
        payload = kwargs.get("json") or {}
        if isinstance(payload, str):
            payload = json.loads(payload)
        if not isinstance(payload, dict):
            raise PatchError("bad_group", "--json 必须是对象", field="--json")
        group = dict(payload.get("group") or payload)
        if not group.get("id"):
            raise PatchError("bad_group", "分组需要 id", field="--json")
        groups = bp.setdefault("block", {}).setdefault("groups", [])
        groups[:] = [item for item in groups if str(item.get("id")) != str(group["id"])]
        groups.append(group)
        changes.append(f"新增/更新分组 {group['id']}")

    elif op == "remove_group":
        group_id = str(kwargs.get("id") or "")
        groups = bp.setdefault("block", {}).setdefault("groups", [])
        before = len(groups)
        groups[:] = [item for item in groups if str(item.get("id")) != group_id]
        if len(groups) == before:
            raise PatchError("missing_group", f"分组不存在: {group_id}", field="--id")
        changes.append(f"删除分组 {group_id}")

    elif op == "apply_plan":
        payload = kwargs.get("json") or {}
        if isinstance(payload, str):
            payload = json.loads(payload)
        operations = payload.get("operations") if isinstance(payload, dict) else payload
        if not isinstance(operations, list) or not operations:
            raise PatchError("bad_plan", "repair-plan 需要非空 operations 列表", field="--json")
        allowed = {"set_label", "move_node", "set_edge", "set_style", "set_global", "set_spec", "add_group", "remove_group"}
        for index, item in enumerate(operations):
            if not isinstance(item, dict):
                raise PatchError("bad_plan", f"operations[{index}] 不是对象", field="--json")
            sub = dict(item)
            sub_op = str(sub.pop("op", ""))
            if sub_op not in allowed:
                raise PatchError("bad_plan", f"不支持的 plan op: {sub_op}", field="--json")
            if sub_op in ("set_global", "set_spec", "set_style") and "json" not in sub:
                for key in ("global", "spec", "style"):
                    if key in sub:
                        sub["json"] = sub.pop(key)
                        break
            if sub_op == "add_group" and "group" in sub and "json" not in sub:
                sub["json"] = sub.pop("group")
            try:
                bp, sub_changes = apply_patch(bp, sub_op, **sub)
                changes.extend(sub_changes)
            except PatchError as exc:
                raise PatchError("plan_failed", f"第 {index + 1} 条操作失败：{exc.message}", field="--json") from exc
        changes.append(f"应用修改计划（{len(operations)} 条）")

    elif op == "set_style":
        target = str(kwargs["target"])
        style = kwargs["json"]
        if isinstance(style, str):
            style = json.loads(style)
        if not isinstance(style, dict):
            raise PatchError("bad_style", "--json 必须是对象", field="--json")
        if target.startswith("node:"):
            node = _find_node(bp, target.split(":", 1)[1])
            old = {key: node.get(key) for key in style}
            for key, value in style.items():
                node[key] = value
            changes.append(f"节点 {target[5:]}: {old} → {style}")
        elif target.startswith("edge:"):
            edge = _find_edge(bp, target.split(":", 1)[1])
            old = edge.get("style", "solid")
            edge["style"] = style.get("style", old)
            for key, value in style.items():
                edge[key] = value
            changes.append(f"边 {target[5:]}: style {old} → {edge['style']}")
        else:
            raise PatchError("bad_target", "target 必须是 node:<id> 或 edge:<id>", field="--target")

    else:
        raise PatchError("unknown_op", f"不支持的 op: {op}", field="--op")

    last_id = kwargs.get("id") or (kwargs.get("node") or {}).get("id")
    if last_id:
        for node in bp.get("block", {}).get("nodes", []):
            if str(node.get("id")) == str(last_id) and not node.get("id"):
                node["id"] = last_id
    validate_basic(bp)
    return bp, changes


def append_changelog(path: Path, op: str, changes: list[str], message: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"## {stamp} · patch `{op}`"]
    if message:
        lines.append(f"- 说明：{message}")
    lines += [f"- {change}" for change in changes]
    text = "\n".join(lines) + "\n"
    with path.open("a", encoding="utf-8") as handle:
        handle.write("\n" + text)


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".patch-", suffix=".json", dir=str(path.parent))
    os.close(fd)
    tmp_path = Path(tmp)
    try:
        tmp_path.write_text(text, encoding="utf-8")
        os.replace(tmp_path, path)
    finally:
        tmp_path.unlink(missing_ok=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Patch a diagram-draw blueprint.")
    parser.add_argument("--blueprint", required=True)
    parser.add_argument("--op", required=True, choices=["set_label", "add_node", "remove_node", "move_node", "set_edge", "set_style", "set_global", "set_spec", "add_group", "remove_group", "apply_plan"])
    parser.add_argument("--id", default="")
    parser.add_argument("--value", default="")
    parser.add_argument("--node", default="", help="JSON object for add_node")
    parser.add_argument("--col", type=int)
    parser.add_argument("--row", type=int)
    parser.add_argument("--x", type=float)
    parser.add_argument("--y", type=float)
    parser.add_argument("--from", dest="from_", default=None)
    parser.add_argument("--to", default=None)
    parser.add_argument("--arrow", default=None)
    parser.add_argument("--label", default=None)
    parser.add_argument("--style", default=None)
    parser.add_argument("--points", default=None, help="JSON array of [x,y]")
    parser.add_argument("--target", default="")
    parser.add_argument("--json", default="")
    parser.add_argument("--out", default="", help="patched blueprint path (default: <stem>.patched.json)")
    parser.add_argument("--changelog", default="", help="changelog path (default: <out>.changelog.md)")
    parser.add_argument("--message", default="")
    parser.add_argument("--render-out", default="", help="optional render output directory")
    parser.add_argument("--no-render", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        bp_path = Path(args.blueprint).resolve()
        bp = load_json(bp_path)
        node = json.loads(args.node) if args.node else None
        patched, changes = apply_patch(
            bp,
            args.op,
            id=args.id,
            value=args.value,
            node=node,
            col=args.col,
            row=args.row,
            x=args.x,
            y=args.y,
            **{"from": args.from_, "to": args.to, "arrow": args.arrow, "label": args.label, "style": args.style, "points": args.points},
            target=args.target,
            json=args.json,
        )
        out_path = Path(args.out).resolve() if args.out else bp_path.with_name(bp_path.stem + ".patched.json")
        changelog = Path(args.changelog).resolve() if args.changelog else out_path.with_name(out_path.stem + ".changelog.md")
        text = json.dumps(patched, ensure_ascii=False, indent=2) + "\n"

        if args.render_out and not args.no_render:
            render_out = Path(args.render_out).resolve()
            render_out.parent.mkdir(parents=True, exist_ok=True)
            temp_dir = Path(tempfile.mkdtemp(prefix=".patch-render-", dir=str(render_out.parent)))
            temp_bp = temp_dir / "blueprint.json"
            temp_render = temp_dir / "render"
            temp_bp.write_text(text, encoding="utf-8")
            command = [
                sys.executable,
                str(Path(__file__).resolve().parent / "render.py"),
                "--blueprint", str(temp_bp),
                "--out", str(temp_render),
            ]
            try:
                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                )
                if result.returncode != 0:
                    print(result.stdout or "", file=sys.stderr)
                    print(result.stderr or "", file=sys.stderr)
                    return result.returncode
                _atomic_write(out_path, text)
                append_changelog(changelog, args.op, changes, args.message)
                render_out.mkdir(parents=True, exist_ok=True)
                for artifact in temp_render.iterdir():
                    if artifact.is_file():
                        shutil.copy2(artifact, render_out / artifact.name)
                print((result.stdout or "").strip())
            finally:
                shutil.rmtree(temp_dir, ignore_errors=True)
        else:
            _atomic_write(out_path, text)
            append_changelog(changelog, args.op, changes, args.message)

        print(f"PATCHED {out_path}")
        for change in changes:
            print(f"- {change}")
        return 0
    except PatchError as exc:
        print(f"ERROR {exc.format()}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR invalid_json | {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
