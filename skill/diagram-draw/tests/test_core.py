from __future__ import annotations

import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import doctor, layout, model, patch, render, routing, rules, symbols, text, timing  # noqa: E402
from scripts.block import render_block  # noqa: E402
from scripts.circuit import render_circuit  # noqa: E402
from scripts.errors import ExportError, SchemaError  # noqa: E402
from scripts.export import html_doc, outline_text_in_svg  # noqa: E402
from scripts.timing import render_timing  # noqa: E402

TEMPLATES = ROOT / "references" / "templates"
PROFILES = ROOT / "references" / "style-profiles"
RULES = ROOT / "references" / "rules.json"


def load_template(name: str) -> dict:
    return model.resolve_blueprint(model.load_json(TEMPLATES / f"{name}.json"), PROFILES)


class TextTests(unittest.TestCase):
    def test_wrap_cjk_width(self):
        lines = text.wrap("存储器组成逻辑框图需要把地址译码器和读写电路画清楚", 220, 28)
        self.assertGreater(len(lines), 1)
        for line in lines:
            self.assertLessEqual(text.measure(line, 28, True), 220.5)

    def test_closing_punctuation_not_line_start(self):
        lines = text.wrap("地址总线，数据总线，控制总线，读写电路，存储矩阵，地址译码器。", 140, 24)
        for line in lines:
            self.assertFalse(line.startswith("，") or line.startswith("。"))

    def test_opening_punctuation_not_line_end(self):
        lines = text.wrap("存储矩阵（存储单元阵列）与地址译码器（字线驱动）", 130, 24)
        for line in lines:
            self.assertFalse(line.endswith("（"))

    def test_escape(self):
        self.assertEqual(text.esc('<a & "b">'), "&lt;a &amp; &quot;b&quot;&gt;")

    def test_fit_min_size_overflow(self):
        block = text.fit_text("这是一个非常非常长的标签", 40, 20, max_size=30, min_size=12)
        self.assertTrue(block.overflow)
        self.assertEqual(block.size, 12)


class LayoutTests(unittest.TestCase):
    def test_grid_span_geometry(self):
        block = {
            "columns": [200, 200, 200],
            "rows": [100, 100],
            "gapX": 50,
            "gapY": 50,
            "nodes": [
                {"id": "a", "label": "A", "col": 1, "row": 1, "colspan": 2, "rowspan": 2},
                {"id": "b", "label": "B", "col": 3, "row": 1},
            ],
        }
        grid = layout.compute_grid(block, model.DEFAULT_STYLE, {"width": 1600, "height": 900})
        x, y, w, h = grid["boxes"]["a"]
        self.assertEqual((w, h), (450, 250))

    def test_canvas_auto_expand(self):
        block = {
            "columns": [300, 300],
            "rows": [200],
            "gapX": 100,
            "gapY": 50,
            "margin": {"left": 50, "right": 50, "top": 50, "bottom": 50},
            "nodes": [{"id": "a", "label": "A", "col": 1, "row": 1}, {"id": "b", "label": "B", "col": 2, "row": 1}],
        }
        grid = layout.compute_grid(block, model.DEFAULT_STYLE, {"width": 500, "height": 300})
        self.assertGreater(grid["width"], 500)

    def test_auto_layout_layers(self):
        nodes = [{"id": x, "label": x} for x in "abcde"]
        edges = [{"from": "a", "to": "b"}, {"from": "a", "to": "c"}, {"from": "b", "to": "d"}, {"from": "c", "to": "d"}, {"from": "d", "to": "e"}]
        info = layout.auto_layout(nodes, edges)
        self.assertEqual(info["layers"]["a"], 0)
        self.assertEqual(info["layers"]["e"], 3)
        self.assertEqual(info["columns"], 4)

    def test_auto_layout_cycle_warning(self):
        nodes = [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}]
        edges = [{"from": "a", "to": "b"}, {"from": "b", "to": "a"}]
        info = layout.auto_layout(nodes, edges)
        self.assertTrue(info["warnings"])

    def test_duplicate_node_id(self):
        bp = {
            "meta": {"canvas": {"width": 800, "height": 600}},
            "block": {"nodes": [{"id": "a", "label": "A"}, {"id": "a", "label": "B"}], "edges": []},
        }
        with self.assertRaises(SchemaError):
            model.validate_basic(bp)

    def test_missing_edge_endpoint(self):
        bp = {
            "meta": {"canvas": {"width": 800, "height": 600}},
            "block": {"nodes": [{"id": "a", "label": "A"}], "edges": [{"id": "e", "from": "a", "to": "z"}]},
        }
        with self.assertRaises(SchemaError):
            model.validate_basic(bp)


class RoutingTests(unittest.TestCase):
    def test_clear_route_is_orthogonal(self):
        src = (0, 0, 80, 40)
        dst = (300, 0, 80, 40)
        route = routing.route_edge(src, dst, [src, dst], (500, 300))
        self.assertGreaterEqual(len(route.points), 2)
        for a, b in zip(route.points, route.points[1:]):
            self.assertTrue(abs(a[0] - b[0]) < 0.01 or abs(a[1] - b[1]) < 0.01)

    def test_route_avoids_obstacle(self):
        src = (0, 0, 80, 40)
        dst = (300, 0, 80, 40)
        obstacle = (150, -40, 80, 120)
        route = routing.route_edge(src, dst, [src, dst, obstacle], (500, 300))
        for a, b in zip(route.points, route.points[1:]):
            for i in range(21):
                t = i / 20
                px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                self.assertFalse(150 < px < 230 and -40 < py < 80)

    def test_crossing_count(self):
        routes = {
            "h": routing.Route([(0, 50), (100, 50)], "direct", 100, 0),
            "v": routing.Route([(50, 0), (50, 100)], "direct", 100, 0),
        }
        count, pairs = routing.count_crossings(routes)
        self.assertEqual(count, 1)
        self.assertEqual(pairs, [("h", "v")])


class SymbolTests(unittest.TestCase):
    def test_pin_rotation_90(self):
        comp = {"id": "r", "type": "resistor", "x": 100, "y": 100, "rot": 90, "mirror": False}
        pins = {p["name"]: (p["x"], p["y"]) for p in symbols.all_pins(comp)}
        self.assertEqual(pins["1"], (100, 70))
        self.assertEqual(pins["2"], (100, 130))

    def test_pin_mirror(self):
        comp = {"id": "j", "type": "connector", "x": 100, "y": 100, "rot": 0, "mirror": True}
        pins = {p["name"]: (p["x"], p["y"]) for p in symbols.all_pins(comp)}
        self.assertEqual(pins["1"], (70, 88))

    def test_unknown_symbol_type(self):
        bp = load_template("rc-lowpass")
        bp["circuit"]["components"][0]["type"] = "not_a_symbol"
        with self.assertRaises(KeyError):
            render_circuit(bp)


class TimingTests(unittest.TestCase):
    def test_timing_template_counts(self):
        bp = load_template("clock-data-timing")
        svg, summary, warnings = render_timing(bp)
        self.assertEqual(len(summary["signals"]), 3)
        self.assertIn("CLK", svg)
        self.assertIn("setup", svg)

    def test_clock_edges_are_vertical(self):
        bp = load_template("clock-data-timing")
        svg, _, _ = render_timing(bp)
        m = re.search(r'data-wave="clock"[^>]*d="([^"]+)"', svg)
        self.assertIsNotNone(m)
        pts = [(float(x), float(y)) for x, y in re.findall(r"[ML] ([\d.]+) ([\d.]+)", m.group(1))]
        for a, b in zip(pts, pts[1:]):
            self.assertTrue(abs(a[0] - b[0]) < 0.01 or abs(a[1] - b[1]) < 0.01)

    def test_out_of_range_event_warns(self):
        bp = load_template("clock-data-timing")
        bp["timing"]["signals"][1]["events"].append({"t": 200, "v": 1})
        _, _, warnings = render_timing(bp)
        self.assertTrue(any("超出" in warning for warning in warnings))


class BlockTests(unittest.TestCase):
    def test_memory_template(self):
        bp = load_template("memory-block")
        svg, summary, warnings = render_block(bp)
        self.assertEqual(len(summary["nodes"]), 9)
        self.assertEqual(len(summary["edges"]), 8)
        self.assertIn('id="node-matrix"', svg)
        self.assertIn("marker-start", svg)
        self.assertIn("marker-end", svg)

    def test_flow_dashed_edge(self):
        bp = load_template("login-flow")
        svg, _, _ = render_block(bp)
        self.assertIn('class="edge dashed"', svg)
        self.assertIn('id="node-decision"', svg)

    def test_text_escape_in_svg(self):
        bp = load_template("memory-block")
        bp["block"]["nodes"][0]["label"] = "<A&B>"
        svg, _, _ = render_block(bp)
        self.assertIn("&lt;A&amp;B&gt;", svg)
        self.assertNotIn("<A&B>", svg)

    def test_auto_layout_25_renders(self):
        bp = load_template("auto-layout-25")
        svg, summary, warnings = render_block(bp)
        self.assertEqual(len(summary["nodes"]), 25)
        self.assertIn("layer-nodes", svg)
        self.assertFalse([w for w in warnings if "退回直连" in w])


class RuleTests(unittest.TestCase):
    def test_memory_rules_pass(self):
        issues = rules.check(load_template("memory-block"), rules.load_rules(RULES))
        self.assertFalse([i for i in issues if i.severity == "error"])

    def test_memory_missing_required(self):
        bp = load_template("memory-block")
        bp["block"]["nodes"] = [n for n in bp["block"]["nodes"] if n["id"] != "rw"]
        bp["block"]["edges"] = [e for e in bp["block"]["edges"] if e["from"] != "rw" and e["to"] != "rw"]
        issues = rules.check(bp, rules.load_rules(RULES))
        self.assertTrue(any(i.code == "missing_required" for i in issues))

    def test_flow_rule_requires_dashed(self):
        bp = load_template("login-flow")
        for edge in bp["block"]["edges"]:
            edge["style"] = "solid"
        issues = rules.check(bp, rules.load_rules(RULES))
        self.assertTrue(any(i.code == "missing_dashed_branch" for i in issues))


class CircuitTests(unittest.TestCase):
    def test_rc_template(self):
        bp = load_template("rc-lowpass")
        svg, summary, warnings = render_circuit(bp)
        self.assertEqual(len(summary["components"]), 4)
        self.assertEqual(len(summary["wires"]), 4)
        self.assertEqual(len(summary["junctions"]), 1)
        self.assertIn("component-r1", svg)
        self.assertIn("wire-w-vin", svg)
        self.assertFalse([w for w in warnings if "未接线" in w])


class PatchTests(unittest.TestCase):
    def test_set_label_changes_one_node(self):
        bp = load_template("memory-block")
        before = copy.deepcopy(bp)
        patched, changes = patch.apply_patch(bp, "set_label", id="rw", value="读写控制电路")
        self.assertEqual(patched["block"]["nodes"][5]["label"], "读写控制电路")
        for i, node in enumerate(patched["block"]["nodes"]):
            if node["id"] != "rw":
                self.assertEqual(node, before["block"]["nodes"][i])
        self.assertTrue(changes)

    def test_set_label_idempotent(self):
        bp = load_template("memory-block")
        once, _ = patch.apply_patch(bp, "set_label", id="rw", value="读写控制电路")
        twice, changes = patch.apply_patch(once, "set_label", id="rw", value="读写控制电路")
        self.assertEqual(once["block"]["nodes"], twice["block"]["nodes"])
        self.assertTrue(any("无变化" in change for change in changes))

    def test_remove_node_removes_edges(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(bp, "remove_node", id="rw")
        self.assertNotIn("rw", [n["id"] for n in patched["block"]["nodes"]])
        self.assertFalse([e for e in patched["block"]["edges"] if e["from"] == "rw" or e["to"] == "rw"])
        self.assertTrue(changes)

    def test_add_node(self):
        bp = load_template("memory-block")
        node = {"id": "buf", "label": "缓冲器", "col": 4, "row": 3}
        patched, changes = patch.apply_patch(bp, "add_node", node=node)
        self.assertIn("buf", [n["id"] for n in patched["block"]["nodes"]])
        self.assertTrue(changes)

    def test_set_edge(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(bp, "set_edge", id="e5", arrow="end")
        edge = next(e for e in patched["block"]["edges"] if e["id"] == "e5")
        self.assertEqual(edge["arrow"], "end")
        self.assertTrue(changes)

    def test_move_node(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(bp, "move_node", id="rw", col=3, row=2)
        node = next(n for n in patched["block"]["nodes"] if n["id"] == "rw")
        self.assertEqual((node["col"], node["row"]), (3, 2))
        self.assertTrue(changes)

    def test_set_style(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(bp, "set_style", target="edge:e5", json={"style": "dashed"})
        edge = next(e for e in patched["block"]["edges"] if e["id"] == "e5")
        self.assertEqual(edge["style"], "dashed")
        self.assertTrue(changes)

    def test_set_global(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(
            bp,
            "set_global",
            json={"canvas": {"width": 1440, "height": 1080}, "gapX": 90, "profile": "compact", "style": {"fontSize": 30}},
        )
        self.assertEqual(patched["meta"]["canvas"]["width"], 1440)
        self.assertEqual(patched["block"]["gapX"], 90)
        self.assertEqual(patched["meta"]["profile"], "compact")
        self.assertEqual(patched["meta"]["style"]["fontSize"], 30)
        self.assertTrue(changes)

    def test_set_spec_and_doctor(self):
        bp = load_template("memory-block")
        spec = doctor.build_spec(bp)
        spec["constraints"]["requireEdgeLabels"] = True
        patched, changes = patch.apply_patch(bp, "set_spec", json=spec)
        self.assertEqual(patched["spec"]["constraints"]["requireEdgeLabels"], True)
        report = doctor.check(patched)
        self.assertTrue(report["specMissing"] is False)
        self.assertTrue(any(issue["kind"] == "missing-edge-label" for issue in report["issues"]))
        self.assertTrue(changes)

    def test_apply_plan(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(
            bp,
            "apply_plan",
            json={"operations": [
                {"op": "set_label", "id": "rw", "value": "读写控制电路"},
                {"op": "move_node", "id": "rw", "col": 3, "row": 2},
                {"op": "set_global", "global": {"gapX": 77}},
                {"op": "add_group", "group": {"id": "test-group", "label": "测试组", "nodes": ["mar"]}},
            ]},
        )
        node = next(n for n in patched["block"]["nodes"] if n["id"] == "rw")
        self.assertEqual(node["label"], "读写控制电路")
        self.assertEqual((node["col"], node["row"]), (3, 2))
        self.assertEqual(patched["block"]["gapX"], 77)
        self.assertIn("test-group", [group["id"] for group in patched["block"]["groups"]])
        self.assertTrue(changes)

    def test_set_node_style(self):
        bp = load_template("memory-block")
        patched, changes = patch.apply_patch(bp, "set_style", target="node:rw", json={"shape": "rounded", "fontSize": 30})
        node = next(n for n in patched["block"]["nodes"] if n["id"] == "rw")
        self.assertEqual(node["shape"], "rounded")
        self.assertEqual(node["fontSize"], 30)
        self.assertTrue(changes)


class SummaryAndExportTests(unittest.TestCase):
    def test_summary_deterministic(self):
        bp = load_template("memory-block")
        self.assertEqual(model.structure_summary(bp), model.structure_summary(copy.deepcopy(bp)))

    def test_html_is_single_file(self):
        doc = html_doc('<svg xmlns="http://www.w3.org/2000/svg"></svg>', "测试")
        self.assertIn("@page", doc)
        self.assertIn("A4 landscape", doc)
        self.assertIn("<svg", doc)

    def test_png_failure_keeps_svg_and_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            with mock.patch("scripts.render.rasterize_svg", side_effect=ExportError("browser_missing", "no browser")):
                code = render.main([
                    "--blueprint", str(TEMPLATES / "memory-block.json"),
                    "--out", str(out),
                    "--formats", "svg,png,html",
                    "--no-rules",
                ])
            self.assertEqual(code, 0)
            self.assertTrue((out / "fig3-1-memory-block.svg").exists())
            self.assertTrue((out / "fig3-1-memory-block.html").exists())
            self.assertFalse(list(out.glob("*.png")))

    def test_outline_text(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><text x="10" y="30" font-size="20" fill="#111111">测试</text></svg>'
        outlined = outline_text_in_svg(svg)
        self.assertNotIn("<text", outlined)
        self.assertIn("outlined-text", outlined)

    def test_check_reports_difference(self):
        with tempfile.TemporaryDirectory() as tmp:
            baseline = Path(tmp) / "baseline.json"
            baseline.write_text(json.dumps({"diagram": "block", "nodes": [], "edges": []}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "render.py"), "--blueprint", str(TEMPLATES / "memory-block.json"), "--check", str(baseline)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                cwd=str(ROOT),
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("CHECK FAILED", result.stderr)


if __name__ == "__main__":
    unittest.main()
