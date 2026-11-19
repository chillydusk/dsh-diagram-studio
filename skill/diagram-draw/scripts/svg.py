"""Small, deterministic SVG builder.

All user text goes through esc(); every node/edge gets a stable id and data-*
attributes so the result can be edited or patched by id.
"""

from __future__ import annotations

from .text import css_font_list, esc


def style_block(style: dict, *, embed_font: bool = False) -> str:
    font = css_font_list(style["font"])
    mono = css_font_list(style["mono"])
    if embed_font:
        font = f'"DiagramEmbed", {font}'
        mono = f'"DiagramEmbed", {mono}'
    return (
        "<style>\n"
        ":root {\n"
        f"  --paper: {style['paper']};\n"
        f"  --ink: {style['ink']};\n"
        f"  --muted: {style['muted']};\n"
        f"  --wire: {style['wire']};\n"
        f"  --bus: {style['bus']};\n"
        f"  --control: {style['control']};\n"
        f"  --group: {style['groupStroke']};\n"
        f"  --stroke: {style['strokeWidth']}px;\n"
        f"  --edge-w: {style['edgeWidth']}px;\n"
        f"  --bus-w: {style['busWidth']}px;\n"
        f"  --control-w: {style['controlWidth']}px;\n"
        f"  --font: {font};\n"
        f"  --mono: {mono};\n"
        "}\n"
        ".bg { fill: var(--paper); }\n"
        ".node rect, .node polygon, .node circle { fill: var(--paper); "
        "stroke: var(--ink); stroke-width: var(--stroke); }\n"
        ".node text { fill: var(--ink); }\n"
        ".node .t-body, .label .t-body, .caption .t-body { font-family: var(--font); }\n"
        ".node .t-mono, .label .t-mono, .caption .t-mono { font-family: var(--mono); }\n"
        ".edge { fill: none; stroke: var(--ink); stroke-width: var(--edge-w); "
        "stroke-linecap: butt; stroke-linejoin: miter; }\n"
        ".edge.dashed { stroke-dasharray: 9 7; }\n"
        ".group-box { fill: none; stroke: var(--group); stroke-width: 1.5; "
        "stroke-dasharray: 8 6; }\n"
        ".label-bg { fill: var(--paper); }\n"
        ".label text, .caption text { fill: var(--ink); }\n"
        ".muted { fill: var(--muted); }\n"
        "</style>"
    )


def root_open(width: int, height: int, title: str, desc: str, blueprint_id: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}" '
        f'data-blueprint="{esc(blueprint_id)}">\n'
        f"<title>{esc(title)}</title>\n<desc>{esc(desc)}</desc>\n"
    )


def marker_defs(style: dict, marker_id: str = "arrow-ink") -> str:
    return (
        f'<defs><marker id="{marker_id}" viewBox="0 0 10 10" refX="10" refY="5" '
        'markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{style["ink"]}"/></marker></defs>'
    )


def group_open(group_id: str, cls: str = "", data: dict | None = None) -> str:
    attrs = [f'id="{esc(group_id)}"']
    if cls:
        attrs.append(f'class="{esc(cls)}"')
    for key, value in (data or {}).items():
        attrs.append(f'{key}="{esc(value)}"')
    return f'<g {" ".join(attrs)}>'


def group_close() -> str:
    return "</g>"


def rect(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str,
    stroke: str,
    width: float,
    rx: float = 0,
    extra: str = "",
) -> str:
    return (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" ry="{rx:.2f}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{width}"{extra}/>'
    )


def polygon(points: list[tuple[float, float]], *, fill: str, stroke: str, width: float) -> str:
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return (
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{width}" stroke-linejoin="miter"/>'
    )


def path(
    d: str,
    *,
    cls: str = "edge",
    fill: str = "none",
    stroke: str | None = None,
    width: float | None = None,
    marker_start: bool = False,
    marker_end: bool = False,
    marker_id: str = "arrow-ink",
    element_id: str | None = None,
    data: dict | None = None,
    dashed: bool = False,
    extra: str = "",
) -> str:
    attrs: list[str] = []
    if element_id:
        attrs.append(f'id="{esc(element_id)}"')
    attrs.append(f'class="{esc(cls)}{" dashed" if dashed else ""}"')
    for key, value in (data or {}).items():
        attrs.append(f'{key}="{esc(value)}"')
    attrs.append(f'fill="{fill}"')
    if stroke:
        attrs.append(f'stroke="{stroke}"')
    if width is not None:
        attrs.append(f'stroke-width="{width}"')
    if marker_start:
        attrs.append(f'marker-start="url(#{marker_id})"')
    if marker_end:
        attrs.append(f'marker-end="url(#{marker_id})"')
    if extra:
        attrs.append(extra.strip())
    return f'<path {" ".join(attrs)} d="{esc(d)}"/>'


def circle(cx: float, cy: float, r: float, *, fill: str, stroke: str | None = None, width: float | None = None, data: dict | None = None) -> str:
    attrs = [f'cx="{cx:.2f}"', f'cy="{cy:.2f}"', f'r="{r:.2f}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
    if width is not None:
        attrs.append(f'stroke-width="{width}"')
    for key, value in (data or {}).items():
        attrs.append(f'{key}="{esc(value)}"')
    return f'<circle {" ".join(attrs)}/>'


def text(
    value: str,
    x: float,
    y: float,
    *,
    size: float,
    family: str,
    fill: str,
    anchor: str = "middle",
    bold: bool = False,
    mono: bool = False,
    overbar: bool = False,
    element_id: str | None = None,
    data: dict | None = None,
    cls: str | None = None,
    opacity: float | None = None,
) -> str:
    attrs: list[str] = []
    if element_id:
        attrs.append(f'id="{esc(element_id)}"')
    attrs.append(f'class="{esc(cls or ("t-mono" if mono else "t-body"))}"')
    for key, value in (data or {}).items():
        attrs.append(f'{key}="{esc(value)}"')
    attrs.append(f'x="{x:.2f}"')
    attrs.append(f'y="{y:.2f}"')
    attrs.append(f'text-anchor="{esc(anchor)}"')
    attrs.append(f'font-family="{esc(family)}"')
    attrs.append(f'font-size="{size:g}"')
    attrs.append(f'font-weight="{"600" if bold else "400"}"')
    attrs.append(f'fill="{fill}"')
    if overbar:
        attrs.append('text-decoration="overline"')
    if opacity is not None:
        attrs.append(f'opacity="{opacity:g}"')
    return f'<text {" ".join(attrs)}>{esc(value)}</text>'


def text_block_lines(
    lines: list[tuple[str, int, bool]],
    cx: float,
    cy: float,
    total_height: float,
    *,
    family: str,
    mono_family: str,
    fill: str,
    mono: bool = False,
    id_prefix: str | None = None,
    overbar: bool = False,
) -> list[str]:
    """Emit one <text> per visual line, using Pillow metrics for baselines."""
    from .text import baseline_for, metrics

    out: list[str] = []
    y = cy - total_height / 2
    for index, (line, size, bold) in enumerate(lines):
        line_h = size * 1.28
        line_center = y + line_h / 2
        ascent, descent = metrics(size, bold)
        baseline = baseline_for(line_center, ascent, descent)
        out.append(
            text(
                line,
                cx,
                baseline,
                size=size,
                family=mono_family if mono else family,
                fill=fill,
                bold=bold,
                mono=mono,
                overbar=overbar,
                element_id=f"{id_prefix}-{index}" if id_prefix else None,
                data={"data-line": line},
            )
        )
        y += line_h
    return out
