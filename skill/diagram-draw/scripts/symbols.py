"""Standard circuit symbols with local paths, pins, and ref/value anchors.

Coordinates are local, centred on (0, 0).  A component's SVG group applies
translate(x, y) rotate(rot) scale(mirror ? -1 : 1, 1).  Pin and text anchors are
transformed with the same matrix so wires can snap to them.
"""

from __future__ import annotations

import math

SYMBOLS: dict[str, dict] = {
    "resistor": {
        "label": "电阻",
        "bbox": (-30, -10, 30, 10),
        "elements": [
            {"d": "M -30 0 L -20 0 L -20 -8 L 20 -8 L 20 8 L -20 8 L -20 0 L 30 0", "fill": "none"},
        ],
        "pins": [{"name": "1", "x": -30, "y": 0, "dir": "left"}, {"name": "2", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -20, "anchor": "middle"},
        "value": {"x": 0, "y": 23, "anchor": "middle"},
    },
    "capacitor": {
        "label": "电容",
        "bbox": (-30, -16, 30, 16),
        "elements": [
            {"d": "M -30 0 L -6 0 M -6 -14 L -6 14 M 6 -14 L 6 14 M 6 0 L 30 0", "fill": "none"},
        ],
        "pins": [{"name": "1", "x": -30, "y": 0, "dir": "left"}, {"name": "2", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -23, "anchor": "middle"},
        "value": {"x": 0, "y": 26, "anchor": "middle"},
    },
    "electrolytic_cap": {
        "label": "电解电容",
        "bbox": (-30, -22, 30, 22),
        "elements": [
            {"d": "M -30 0 L -6 0 M -6 -14 L -6 14 M 6 -14 Q 14 0 6 14 M 6 0 L 30 0", "fill": "none"},
            {"d": "M 12 -20 L 18 -20 M 15 -23 L 15 -17", "fill": "none"},
        ],
        "pins": [{"name": "1", "x": -30, "y": 0, "dir": "left"}, {"name": "2", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -28, "anchor": "middle"},
        "value": {"x": 0, "y": 31, "anchor": "middle"},
    },
    "inductor": {
        "label": "电感",
        "bbox": (-30, -12, 30, 12),
        "elements": [
            {"d": "M -30 0 L -20 0 A 6 6 0 0 1 -8 0 A 6 6 0 0 1 4 0 A 6 6 0 0 1 16 0 L 30 0", "fill": "none"},
        ],
        "pins": [{"name": "1", "x": -30, "y": 0, "dir": "left"}, {"name": "2", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -20, "anchor": "middle"},
        "value": {"x": 0, "y": 23, "anchor": "middle"},
    },
    "diode": {
        "label": "二极管",
        "bbox": (-30, -14, 30, 14),
        "elements": [
            {"d": "M -30 0 L -8 0 M 10 0 L 30 0", "fill": "none"},
            {"d": "M -8 -12 L 10 0 L -8 12 Z", "fill": "ink"},
            {"d": "M 10 -12 L 10 12", "fill": "none"},
        ],
        "pins": [{"name": "A", "x": -30, "y": 0, "dir": "left"}, {"name": "K", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -22, "anchor": "middle"},
        "value": {"x": 0, "y": 25, "anchor": "middle"},
    },
    "led": {
        "label": "LED",
        "bbox": (-30, -24, 30, 16),
        "elements": [
            {"d": "M -30 0 L -8 0 M 10 0 L 30 0", "fill": "none"},
            {"d": "M -8 -12 L 10 0 L -8 12 Z", "fill": "ink"},
            {"d": "M 10 -12 L 10 12", "fill": "none"},
            {"d": "M 12 -14 L 20 -22 M 22 -12 L 30 -20 M 18 -18 L 22 -12", "fill": "none"},
        ],
        "pins": [{"name": "A", "x": -30, "y": 0, "dir": "left"}, {"name": "K", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -32, "anchor": "middle"},
        "value": {"x": 0, "y": 25, "anchor": "middle"},
    },
    "zener": {
        "label": "稳压管",
        "bbox": (-30, -16, 30, 16),
        "elements": [
            {"d": "M -30 0 L -8 0 M 10 0 L 30 0", "fill": "none"},
            {"d": "M -8 -12 L 10 0 L -8 12 Z", "fill": "ink"},
            {"d": "M 10 -12 L 10 12 M 10 -12 L 4 -16 M 10 12 L 16 16", "fill": "none"},
        ],
        "pins": [{"name": "A", "x": -30, "y": 0, "dir": "left"}, {"name": "K", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -24, "anchor": "middle"},
        "value": {"x": 0, "y": 27, "anchor": "middle"},
    },
    "npn": {
        "label": "NPN",
        "bbox": (-32, -34, 32, 34),
        "elements": [
            {"d": "M -24 0 L -8 0 M -8 -14 L -8 14 M -8 -4 L 10 -20 L 10 -30 M -8 4 L 10 20 L 10 30", "fill": "none"},
            {"d": "M 3 11 L 10 20 L 2 21 Z", "fill": "ink"},
        ],
        "circles": [{"cx": 0, "cy": 0, "r": 24, "fill": "none"}],
        "pins": [
            {"name": "B", "x": -30, "y": 0, "dir": "left"},
            {"name": "C", "x": 10, "y": -30, "dir": "top"},
            {"name": "E", "x": 10, "y": 30, "dir": "bottom"},
        ],
        "ref": {"x": 0, "y": -40, "anchor": "middle"},
        "value": {"x": 0, "y": 46, "anchor": "middle"},
    },
    "pnp": {
        "label": "PNP",
        "bbox": (-32, -34, 32, 34),
        "elements": [
            {"d": "M -24 0 L -8 0 M -8 -14 L -8 14 M -8 -4 L 10 -20 L 10 -30 M -8 4 L 10 20 L 10 30", "fill": "none"},
            {"d": "M -3 11 L -8 4 L -1 3 Z", "fill": "ink"},
        ],
        "circles": [{"cx": 0, "cy": 0, "r": 24, "fill": "none"}],
        "pins": [
            {"name": "B", "x": -30, "y": 0, "dir": "left"},
            {"name": "C", "x": 10, "y": -30, "dir": "top"},
            {"name": "E", "x": 10, "y": 30, "dir": "bottom"},
        ],
        "ref": {"x": 0, "y": -40, "anchor": "middle"},
        "value": {"x": 0, "y": 46, "anchor": "middle"},
    },
    "nmos": {
        "label": "NMOS",
        "bbox": (-32, -34, 20, 34),
        "elements": [
            {"d": "M -30 0 L -24 0 M -24 -14 L -24 14 M -16 -14 L -16 14 M -16 -12 L 8 -12 L 8 -30 M -16 12 L 8 12 L 8 30", "fill": "none"},
            {"d": "M -2 12 L 8 12 L 0 6 Z", "fill": "ink"},
        ],
        "pins": [
            {"name": "G", "x": -30, "y": 0, "dir": "left"},
            {"name": "D", "x": 8, "y": -30, "dir": "top"},
            {"name": "S", "x": 8, "y": 30, "dir": "bottom"},
        ],
        "ref": {"x": 0, "y": -40, "anchor": "middle"},
        "value": {"x": 0, "y": 46, "anchor": "middle"},
    },
    "pmos": {
        "label": "PMOS",
        "bbox": (-32, -34, 20, 34),
        "elements": [
            {"d": "M -30 0 L -24 0 M -24 -14 L -24 14 M -16 -14 L -16 14 M -16 -12 L 8 -12 L 8 -30 M -16 12 L 8 12 L 8 30", "fill": "none"},
            {"d": "M 0 12 L -8 12 L 0 6 Z", "fill": "ink"},
        ],
        "pins": [
            {"name": "G", "x": -30, "y": 0, "dir": "left"},
            {"name": "D", "x": 8, "y": -30, "dir": "top"},
            {"name": "S", "x": 8, "y": 30, "dir": "bottom"},
        ],
        "ref": {"x": 0, "y": -40, "anchor": "middle"},
        "value": {"x": 0, "y": 46, "anchor": "middle"},
    },
    "opamp": {
        "label": "运放",
        "bbox": (-30, -28, 32, 28),
        "elements": [
            {"d": "M -24 -26 L 26 0 L -24 26 Z", "fill": "none"},
            {"d": "M -16 -10 L -8 -10 M -12 -14 L -12 -6", "fill": "none"},
            {"d": "M -16 10 L -8 10", "fill": "none"},
        ],
        "pins": [
            {"name": "+", "x": -30, "y": -10, "dir": "left"},
            {"name": "-", "x": -30, "y": 10, "dir": "left"},
            {"name": "OUT", "x": 30, "y": 0, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -36, "anchor": "middle"},
        "value": {"x": 0, "y": 40, "anchor": "middle"},
    },
    "and": {
        "label": "与门",
        "bbox": (-30, -22, 26, 22),
        "elements": [{"d": "M -24 -20 L 0 -20 A 20 20 0 0 1 0 20 L -24 20 Z", "fill": "none"}],
        "pins": [
            {"name": "A", "x": -30, "y": -10, "dir": "left"},
            {"name": "B", "x": -30, "y": 10, "dir": "left"},
            {"name": "Y", "x": 24, "y": 0, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -30, "anchor": "middle"},
        "value": {"x": 0, "y": 32, "anchor": "middle"},
    },
    "or": {
        "label": "或门",
        "bbox": (-30, -22, 30, 22),
        "elements": [{"d": "M -24 -20 Q 6 -20 26 0 Q 6 20 -24 20 Q -8 0 -24 -20 Z", "fill": "none"}],
        "pins": [
            {"name": "A", "x": -30, "y": -10, "dir": "left"},
            {"name": "B", "x": -30, "y": 10, "dir": "left"},
            {"name": "Y", "x": 28, "y": 0, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -30, "anchor": "middle"},
        "value": {"x": 0, "y": 32, "anchor": "middle"},
    },
    "not": {
        "label": "非门",
        "bbox": (-30, -22, 28, 22),
        "elements": [
            {"d": "M -20 -20 L 14 0 L -20 20 Z", "fill": "none"},
        ],
        "circles": [{"cx": 18, "cy": 0, "r": 4, "fill": "paper"}],
        "pins": [{"name": "A", "x": -30, "y": 0, "dir": "left"}, {"name": "Y", "x": 24, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -30, "anchor": "middle"},
        "value": {"x": 0, "y": 32, "anchor": "middle"},
    },
    "nand": {
        "label": "与非门",
        "bbox": (-30, -22, 32, 22),
        "elements": [{"d": "M -24 -20 L 0 -20 A 20 20 0 0 1 0 20 L -24 20 Z", "fill": "none"}],
        "circles": [{"cx": 24, "cy": 0, "r": 4, "fill": "paper"}],
        "pins": [
            {"name": "A", "x": -30, "y": -10, "dir": "left"},
            {"name": "B", "x": -30, "y": 10, "dir": "left"},
            {"name": "Y", "x": 30, "y": 0, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -30, "anchor": "middle"},
        "value": {"x": 0, "y": 32, "anchor": "middle"},
    },
    "nor": {
        "label": "或非门",
        "bbox": (-30, -22, 34, 22),
        "elements": [{"d": "M -24 -20 Q 6 -20 26 0 Q 6 20 -24 20 Q -8 0 -24 -20 Z", "fill": "none"}],
        "circles": [{"cx": 30, "cy": 0, "r": 4, "fill": "paper"}],
        "pins": [
            {"name": "A", "x": -30, "y": -10, "dir": "left"},
            {"name": "B", "x": -30, "y": 10, "dir": "left"},
            {"name": "Y", "x": 36, "y": 0, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -30, "anchor": "middle"},
        "value": {"x": 0, "y": 32, "anchor": "middle"},
    },
    "xor": {
        "label": "异或门",
        "bbox": (-32, -22, 32, 22),
        "elements": [
            {"d": "M -24 -20 Q 6 -20 26 0 Q 6 20 -24 20 Q -8 0 -24 -20 Z", "fill": "none"},
            {"d": "M -32 -20 Q -16 0 -32 20", "fill": "none"},
        ],
        "pins": [
            {"name": "A", "x": -32, "y": -10, "dir": "left"},
            {"name": "B", "x": -32, "y": 10, "dir": "left"},
            {"name": "Y", "x": 28, "y": 0, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -30, "anchor": "middle"},
        "value": {"x": 0, "y": 32, "anchor": "middle"},
    },
    "dff": {
        "label": "D 触发器",
        "bbox": (-30, -36, 32, 36),
        "elements": [
            {"d": "M -26 -34 L 26 -34 L 26 34 L -26 34 Z", "fill": "none"},
            {"d": "M -26 14 L -20 20 L -26 26", "fill": "none"},
        ],
        "pins": [
            {"name": "D", "x": -30, "y": -20, "dir": "left"},
            {"name": "CLK", "x": -30, "y": 20, "dir": "left"},
            {"name": "Q", "x": 30, "y": -20, "dir": "right"},
            {"name": "Qn", "x": 30, "y": 20, "dir": "right"},
        ],
        "texts": [
            {"text": "D", "x": -18, "y": -14, "size": 10, "anchor": "start"},
            {"text": "CLK", "x": -18, "y": 26, "size": 8, "anchor": "start"},
            {"text": "Q", "x": 18, "y": -14, "size": 10, "anchor": "end"},
            {"text": "Q", "x": 18, "y": 26, "size": 9, "anchor": "end", "overbar": True},
        ],
        "ref": {"x": 0, "y": -44, "anchor": "middle"},
        "value": {"x": 0, "y": 46, "anchor": "middle"},
    },
    "vcc": {
        "label": "VCC",
        "bbox": (-10, -20, 10, 20),
        "elements": [{"d": "M 0 20 L 0 -14 M -8 -6 L 0 -16 L 8 -6", "fill": "none"}],
        "pins": [{"name": "VCC", "x": 0, "y": 20, "dir": "bottom"}],
        "ref": None,
        "value": None,
    },
    "gnd": {
        "label": "GND",
        "bbox": (-16, -20, 16, 12),
        "elements": [
            {"d": "M 0 -20 L 0 0 M -14 0 L 14 0 M -9 5 L 9 5 M -4 10 L 4 10", "fill": "none"},
        ],
        "pins": [{"name": "GND", "x": 0, "y": -20, "dir": "top"}],
        "ref": None,
        "value": None,
    },
    "switch": {
        "label": "开关",
        "bbox": (-30, -20, 30, 8),
        "elements": [
            {"d": "M -26 0 L -10 0 M -10 0 L 14 -16 M 14 0 L 26 0", "fill": "none"},
            {"d": "M -10 0 m -2 0 a 2 2 0 1 0 4 0 a 2 2 0 1 0 -4 0", "fill": "none"},
            {"d": "M 14 0 m -2 0 a 2 2 0 1 0 4 0 a 2 2 0 1 0 -4 0", "fill": "none"},
        ],
        "pins": [{"name": "1", "x": -30, "y": 0, "dir": "left"}, {"name": "2", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -24, "anchor": "middle"},
        "value": {"x": 0, "y": 16, "anchor": "middle"},
    },
    "crystal": {
        "label": "晶振",
        "bbox": (-30, -16, 30, 16),
        "elements": [
            {"d": "M -30 0 L -12 0 M -12 -14 L -12 14 M 12 -14 L 12 14 M 12 0 L 30 0", "fill": "none"},
            {"d": "M -8 -10 L 8 -10 L 8 10 L -8 10 Z", "fill": "none"},
        ],
        "pins": [{"name": "1", "x": -30, "y": 0, "dir": "left"}, {"name": "2", "x": 30, "y": 0, "dir": "right"}],
        "ref": {"x": 0, "y": -24, "anchor": "middle"},
        "value": {"x": 0, "y": 26, "anchor": "middle"},
    },
    "connector": {
        "label": "连接器",
        "bbox": (-24, -28, 30, 28),
        "elements": [
            {"d": "M -20 -24 L 20 -24 L 20 24 L -20 24 Z", "fill": "none"},
            {"d": "M 20 -12 L 30 -12 M 20 12 L 30 12", "fill": "none"},
        ],
        "pins": [
            {"name": "1", "x": 30, "y": -12, "dir": "right"},
            {"name": "2", "x": 30, "y": 12, "dir": "right"},
        ],
        "ref": {"x": 0, "y": -34, "anchor": "middle"},
        "value": {"x": 0, "y": 34, "anchor": "middle"},
    },
}


def get_symbol(symbol_type: str) -> dict:
    if symbol_type not in SYMBOLS:
        raise KeyError(symbol_type)
    return SYMBOLS[symbol_type]


def _rotate(x: float, y: float, rot: int) -> tuple[float, float]:
    rot = int(rot) % 360
    if rot == 90:
        return (-y, x)
    if rot == 180:
        return (-x, -y)
    if rot == 270:
        return (y, -x)
    return (x, y)


def transform_local(x: float, y: float, rot: int, mirror: bool) -> tuple[float, float]:
    if mirror:
        x = -x
    return _rotate(x, y, rot)


def pin_point(comp: dict, pin: dict) -> tuple[float, float]:
    lx, ly = transform_local(float(pin["x"]), float(pin["y"]), int(comp.get("rot", 0)), bool(comp.get("mirror", False)))
    return (float(comp["x"]) + lx, float(comp["y"]) + ly)


def all_pins(comp: dict) -> list[dict]:
    symbol = get_symbol(str(comp["type"]))
    out = []
    for pin in symbol.get("pins", []):
        x, y = pin_point(comp, pin)
        out.append({"name": pin["name"], "x": x, "y": y, "dir": pin.get("dir", "")})
    return out


def transformed_bbox(comp: dict) -> tuple[float, float, float, float]:
    symbol = get_symbol(str(comp["type"]))
    x0, y0, x1, y1 = symbol["bbox"]
    points = [
        transform_local(x0, y0, int(comp.get("rot", 0)), bool(comp.get("mirror", False))),
        transform_local(x0, y1, int(comp.get("rot", 0)), bool(comp.get("mirror", False))),
        transform_local(x1, y0, int(comp.get("rot", 0)), bool(comp.get("mirror", False))),
        transform_local(x1, y1, int(comp.get("rot", 0)), bool(comp.get("mirror", False))),
    ]
    xs = [p[0] + float(comp["x"]) for p in points]
    ys = [p[1] + float(comp["y"]) for p in points]
    return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def transform_anchor(comp: dict, anchor: dict | None) -> tuple[float, float, str] | None:
    if not anchor:
        return None
    lx, ly = transform_local(float(anchor["x"]), float(anchor["y"]), int(comp.get("rot", 0)), bool(comp.get("mirror", False)))
    return (float(comp["x"]) + lx, float(comp["y"]) + ly, str(anchor.get("anchor", "middle")))


def symbol_svg(comp: dict, style: dict) -> str:
    symbol = get_symbol(str(comp["type"]))
    x, y = float(comp["x"]), float(comp["y"])
    rot = int(comp.get("rot", 0))
    mirror = bool(comp.get("mirror", False))
    transform = f"translate({x:.2f} {y:.2f}) rotate({rot})"
    if mirror:
        transform += " scale(-1 1)"
    parts = [f'<g transform="{transform}" data-kind="symbol" data-type="{comp["type"]}">']
    for element in symbol.get("elements", []):
        fill = style["ink"] if element.get("fill") == "ink" else "none"
        parts.append(
            f'<path d="{element["d"]}" fill="{fill}" stroke="{style["ink"]}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
            f'vector-effect="non-scaling-stroke"/>'
        )
    for circle in symbol.get("circles", []):
        fill = style["paper"] if circle.get("fill") == "paper" else "none"
        parts.append(
            f'<circle cx="{circle["cx"]}" cy="{circle["cy"]}" r="{circle["r"]}" '
            f'fill="{fill}" stroke="{style["ink"]}" stroke-width="2" '
            f'vector-effect="non-scaling-stroke"/>'
        )
    for item in symbol.get("texts", []):
        overbar = ' text-decoration="overline"' if item.get("overbar") else ""
        parts.append(
            f'<text x="{item["x"]}" y="{item["y"]}" text-anchor="{item.get("anchor", "middle")}" '
            f'font-family="{style["font"]}" font-size="{item.get("size", 10)}" '
            f'font-weight="600" fill="{style["ink"]}"{overbar}>{item["text"]}</text>'
        )
    parts.append("</g>")
    return "".join(parts)


def symbol_pin_transform(comp: dict, pin: dict) -> tuple[float, float]:
    return pin_point(comp, pin)
