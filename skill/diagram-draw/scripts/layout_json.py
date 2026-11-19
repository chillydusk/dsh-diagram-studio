#!/usr/bin/env python3
"""Emit layout boxes for the Studio preview overlay.

This is a read-only bridge: no files are written.  The Client uses the boxes to
put transparent hit areas over the PNG so clicking a block selects it.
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
    from scripts.layout import compute_grid, group_boxes
    from scripts.model import load_json, resolve_blueprint
else:
    from .layout import compute_grid, group_boxes
    from .model import load_json, resolve_blueprint

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--blueprint", required=True)
    parser.add_argument("--profile-dir", default=str(ROOT / "references" / "style-profiles"))
    args = parser.parse_args(argv)
    bp = resolve_blueprint(load_json(Path(args.blueprint)), Path(args.profile_dir))
    meta = bp.get("meta", {})
    if "block" not in bp:
        print(json.dumps({"canvas": meta.get("canvas", {}), "nodes": {}, "groups": {}}, ensure_ascii=False))
        return 0
    grid = compute_grid(bp["block"], meta["style"], meta.get("canvas", {}))
    groups = group_boxes(bp["block"], grid["boxes"])
    payload = {
        "canvas": {"width": grid["width"], "height": grid["height"]},
        "nodes": {
            node_id: {"x": box[0], "y": box[1], "w": box[2], "h": box[3]}
            for node_id, box in grid["boxes"].items()
        },
        "groups": {
            group_id: {"x": box[0], "y": box[1], "w": box[2], "h": box[3]}
            for group_id, box in groups.items()
        },
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
