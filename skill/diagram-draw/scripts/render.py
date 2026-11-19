#!/usr/bin/env python3
"""diagram-draw CLI.

Examples
--------
python scripts/render.py --blueprint references/templates/memory-block.json --out examples/memory-block
python scripts/render.py --blueprint my.json --out diagrams/my-fig --formats svg,png,html
python scripts/render.py --blueprint my.json --check examples/memory-block/baseline.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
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
    from scripts.block import render_block
    from scripts.circuit import render_circuit
    from scripts.errors import DiagramError, ExportError
    from scripts.export import OutputTransaction, embed_font_in_svg, html_doc, outline_text_in_svg, rasterize_svg
    from scripts.model import (
        diagram_kind,
        file_stem,
        load_json,
        resolve_blueprint,
        structure_summary,
        validate_basic,
    )
    from scripts.rules import check as check_rules
    from scripts.rules import load_rules
    from scripts.timing import render_timing
else:
    from .block import render_block
    from .circuit import render_circuit
    from .errors import DiagramError, ExportError
    from .export import OutputTransaction, embed_font_in_svg, html_doc, outline_text_in_svg, rasterize_svg
    from .model import (
        diagram_kind,
        file_stem,
        load_json,
        resolve_blueprint,
        structure_summary,
        validate_basic,
    )
    from .rules import check as check_rules
    from .rules import load_rules
    from .timing import render_timing

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROFILE_DIR = ROOT / "references" / "style-profiles"
DEFAULT_RULES = ROOT / "references" / "rules.json"


def _comparable(summary: dict) -> dict:
    keys = [
        "diagram",
        "subtype",
        "canvas",
        "profile",
        "layout",
        "nodes",
        "edges",
        "groups",
        "signals",
        "markers",
        "components",
        "wires",
        "junctions",
        "texts",
    ]
    return {key: summary[key] for key in keys if key in summary}


def _diff(expected: dict, actual: dict) -> str:
    left = json.dumps(_comparable(expected), ensure_ascii=False, indent=2, sort_keys=True).splitlines()
    right = json.dumps(_comparable(actual), ensure_ascii=False, indent=2, sort_keys=True).splitlines()
    return "\n".join(difflib.unified_diff(left, right, fromfile="baseline", tofile="rendered", lineterm=""))


def _parse_formats(value: str) -> set[str]:
    allowed = {"svg", "png", "html"}
    items = {item.strip().lower() for item in value.split(",") if item.strip()}
    bad = items - allowed
    if bad:
        raise DiagramError("bad_formats", f"不支持的导出格式: {', '.join(sorted(bad))}", suggestion="使用 svg,png,html")
    return items or {"svg"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render a diagram-draw blueprint deterministically.")
    parser.add_argument("--blueprint", required=True, help="blueprint JSON path")
    parser.add_argument("--out", default="", help="output directory (default: diagrams/<id>)")
    parser.add_argument("--formats", default="svg,png,html", help="comma list: svg,png,html")
    parser.add_argument("--profile-dir", default=str(DEFAULT_PROFILE_DIR))
    parser.add_argument("--rules", default=str(DEFAULT_RULES))
    parser.add_argument("--no-rules", action="store_true", help="skip standard-element rules")
    parser.add_argument("--check", default="", help="compare structure summary with a baseline.json")
    parser.add_argument("--baseline", action="store_true", help="write baseline.json into the output folder")
    parser.add_argument("--embed-font", action="store_true", help="subset and embed a CJK font")
    parser.add_argument("--outline-text", action="store_true", help="convert text to paths (not editable afterwards)")
    parser.add_argument("--json", action="store_true", help="print summary JSON")
    parser.add_argument("--debug", action="store_true", help="show traceback on internal errors")
    return parser


def run(args: argparse.Namespace) -> int:
    bp_path = Path(args.blueprint).resolve()
    bp = resolve_blueprint(load_json(bp_path), Path(args.profile_dir))
    validate_basic(bp)
    kind = diagram_kind(bp)

    if not args.no_rules:
        issues = check_rules(bp, load_rules(Path(args.rules)))
        errors = [issue for issue in issues if issue.severity == "error"]
        warnings = [issue for issue in issues if issue.severity != "error"]
        for issue in warnings:
            print(f"WARN {issue.format()}", file=sys.stderr)
        if errors:
            for issue in errors:
                print(f"ERROR {issue.format()}", file=sys.stderr)
            return 2

    if kind == "block":
        svg_text, summary, warnings = render_block(bp, embed_font=args.embed_font)
    elif kind == "timing":
        svg_text, summary, warnings = render_timing(bp, embed_font=args.embed_font)
    else:
        svg_text, summary, warnings = render_circuit(bp, embed_font=args.embed_font)

    for warning in warnings:
        print(f"WARN {warning}", file=sys.stderr)

    if args.embed_font:
        texts = summary.get("texts", [])
        svg_text, embed_warning = embed_font_in_svg(svg_text, texts)
        if embed_warning:
            print(f"WARN {embed_warning}", file=sys.stderr)

    if args.outline_text:
        svg_text = outline_text_in_svg(svg_text)

    if args.check:
        baseline_path = Path(args.check)
        if not baseline_path.exists():
            raise DiagramError("baseline_missing", f"找不到 baseline: {baseline_path}", suggestion="先用 --baseline 生成")
        expected = load_json(baseline_path)
        if _comparable(expected) != _comparable(summary):
            print("CHECK FAILED\n" + _diff(expected, summary), file=sys.stderr)
            return 1
        print(f"CHECK OK {baseline_path}")
        if args.json:
            print(json.dumps(_comparable(summary), ensure_ascii=False, indent=2))
        return 0

    out_dir = Path(args.out).resolve() if args.out else (Path.cwd() / "diagrams" / str(bp["meta"].get("id", "diagram")))
    formats = _parse_formats(args.formats)
    actual_formats = set(formats)
    base = file_stem(bp["meta"])

    txn = OutputTransaction(out_dir)
    try:
        svg_path = txn.write_text(f"{base}.svg", svg_text)
        if "png" in formats:
            try:
                rasterize_svg(svg_path, txn.path(f"{base}.png"), int(summary["canvas"][0]), int(summary["canvas"][1]))
            except ExportError as exc:
                actual_formats.discard("png")
                txn.files.pop(f"{base}.png", None)
                warnings.append(f"PNG 导出失败，已保留 SVG/HTML：{exc.message}")
                print(f"WARN {warnings[-1]}", file=sys.stderr)
        if "html" in formats:
            txn.write_text(f"{base}.html", html_doc(svg_text, str(bp["meta"].get("title", base))))
        if args.baseline or True:
            txn.write_text("baseline.json", json.dumps(_comparable(summary), ensure_ascii=False, indent=2) + "\n")
        if bp_path != (out_dir / "blueprint.json").resolve():
            txn.write_text("blueprint.json", bp_path.read_text(encoding="utf-8"))
        if not (out_dir / "changelog.md").exists():
            today = dt.date.today().isoformat()
            lines = [
                "# changelog",
                "",
                f"## {today} · 初次渲染",
                "",
                f"- 蓝图：`{bp_path.name}`",
                f"- 图元：{len(summary.get('nodes', summary.get('components', summary.get('signals', []))))}",
                f"- 连线：{len(summary.get('edges', summary.get('wires', [])))}",
                f"- 输出：{', '.join(sorted(actual_formats))}",
            ]
            if summary.get("crossings") is not None:
                lines.append(f"- 连线交叉：{summary.get('crossings')}")
            if warnings:
                lines.append("- 自检警告：")
                lines.extend(f"  - {warning}" for warning in warnings)
            txn.write_text("changelog.md", "\n".join(lines) + "\n")
        txn.commit()
    except Exception:
        txn.abort()
        raise

    if "png" in formats and "png" not in actual_formats:
        (out_dir / f"{base}.png").unlink(missing_ok=True)

    print(f"OK {base}")
    print(f"OUT {out_dir}")
    print(f"SVG {out_dir / (base + '.svg')}")
    if "png" in actual_formats:
        print(f"PNG {out_dir / (base + '.png')}")
    if "html" in formats:
        print(f"HTML {out_dir / (base + '.html')}")
    if args.json:
        print(json.dumps(_comparable(summary), ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run(args)
    except DiagramError as exc:
        print(f"ERROR {exc.format()}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130
    except Exception as exc:
        if args.debug:
            raise
        print(f"ERROR [internal] {exc}", file=sys.stderr)
        print("建议: 加 --debug 查看 traceback，或先检查蓝图字段 id/from/to/points", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
