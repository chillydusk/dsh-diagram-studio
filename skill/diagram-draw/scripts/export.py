"""SVG/PNG/HTML export, font embedding, and atomic output transactions."""

from __future__ import annotations

import base64
import html
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from .errors import ExportError
from .text import FONT_NOTO, FONT_BOLD, FONT_REGULAR


def find_browser() -> Path | None:
    candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
    ]
    for path in candidates:
        if path.exists():
            return path
    for name in ("msedge", "chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def rasterize_svg(svg_path: Path, png_path: Path, width: int, height: int) -> None:
    browser = find_browser()
    if browser is None:
        raise ExportError(
            "browser_missing",
            "未找到 Edge/Chrome，无法把 SVG 转成 PNG",
            suggestion="保留 SVG/HTML 交付，或安装 Chromium 后重试",
        )
    tmp = png_path.with_name(png_path.stem + "@2x.png")
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={width},{height}",
        f"--screenshot={tmp}",
        svg_path.as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0 or not tmp.exists():
        raise ExportError(
            "png_render_failed",
            "浏览器截图失败",
            suggestion="检查 SVG 是否能单独打开；或改用 --formats svg,html",
        )
    try:
        with Image.open(tmp) as im:
            im = im.convert("RGB")
            if im.size != (width * 2, height * 2):
                raise ExportError(
                    "png_size_mismatch",
                    f"截图尺寸异常: {im.size}",
                    suggestion="确认浏览器支持 --force-device-scale-factor",
                )
            im.resize((width, height), Image.Resampling.LANCZOS).save(png_path, "PNG", optimize=True)
    finally:
        tmp.unlink(missing_ok=True)


def outline_text_in_svg(svg_text: str) -> str:
    """Convert every <text> to glyph paths.  The result is not text-editable."""
    try:
        import xml.etree.ElementTree as ET

        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.ttLib import TTFont
    except Exception as exc:
        raise ExportError(
            "outline_unavailable",
            "fontTools 不可用，无法执行 --outline-text",
            suggestion="安装 fonttools，或保留默认 <text> 可编辑输出",
        ) from exc

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    root = ET.fromstring(svg_text)
    parent_map = {child: parent for parent in root.iter() for child in parent}
    font_cache: dict[bool, tuple[TTFont, dict, object, object, int]] = {}

    def load(bold: bool):
        if bold in font_cache:
            return font_cache[bold]
        path = FONT_BOLD if bold and FONT_BOLD.exists() else FONT_REGULAR
        font = TTFont(str(path), fontNumber=0)
        cmap = font.getBestCmap()
        glyph_set = font.getGlyphSet()
        hmtx = font["hmtx"]
        upem = font["head"].unitsPerEm
        font_cache[bold] = (font, cmap, glyph_set, hmtx, upem)
        return font_cache[bold]

    for elem in list(root.iter("{http://www.w3.org/2000/svg}text")):
        value = "".join(elem.itertext())
        if not value:
            continue
        parent = parent_map.get(elem)
        if parent is None:
            continue
        x = float(elem.get("x", "0"))
        y = float(elem.get("y", "0"))
        size = float(elem.get("font-size", "16"))
        anchor = elem.get("text-anchor", "start")
        try:
            bold = int(float(elem.get("font-weight", "400"))) >= 600
        except ValueError:
            bold = False
        fill = elem.get("fill", "#111111")
        if fill in {"currentColor", "inherit", "none"}:
            fill = "#111111"
        _, cmap, glyph_set, hmtx, upem = load(bold)
        glyphs: list[tuple[str, int]] = []
        total_advance = 0
        for char in value:
            name = cmap.get(ord(char))
            if name is None:
                name = cmap.get(ord("?"))
            if name is None:
                continue
            advance = int(hmtx[name][0])
            pen = SVGPathPen(glyph_set)
            glyph_set[name].draw(pen)
            glyphs.append((pen.getCommands(), advance))
            total_advance += advance
        if not glyphs:
            continue
        total_px = total_advance * size / upem
        start_x = x - (total_px / 2 if anchor == "middle" else total_px if anchor == "end" else 0)
        group = ET.Element("{http://www.w3.org/2000/svg}g")
        group.set("data-kind", "outlined-text")
        group.set("data-text", value)
        if elem.get("id"):
            group.set("id", f"outlined-{elem.get('id')}")
        group.set("transform", f"translate({start_x:.3f} {y:.3f}) scale({size / upem:.8f} {-size / upem:.8f})")
        cursor = 0
        for d, advance in glyphs:
            path_elem = ET.SubElement(group, "{http://www.w3.org/2000/svg}path")
            path_elem.set("d", d)
            path_elem.set("fill", fill)
            path_elem.set("transform", f"translate({cursor} 0)")
            cursor += advance
        index = list(parent).index(elem)
        parent.remove(elem)
        parent.insert(index, group)
        if elem.get("text-decoration") == "overline":
            line = ET.Element("{http://www.w3.org/2000/svg}path")
            line.set("d", f"M {start_x:.3f} {y - size * 0.95:.3f} L {start_x + total_px:.3f} {y - size * 0.95:.3f}")
            line.set("fill", "none")
            line.set("stroke", fill)
            line.set("stroke-width", f"{max(1.0, size * 0.06):.2f}")
            parent.insert(index + 1, line)
    return ET.tostring(root, encoding="unicode") + "\n"


def html_doc(svg_text: str, title: str) -> str:
    safe_title = html.escape(title or "diagram")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{safe_title}</title>
<style>
@page {{ size: A4 landscape; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #fff; }}
.page {{ width: 297mm; height: 210mm; display: flex; align-items: center; justify-content: center; }}
.page > svg {{ width: 100%; height: 100%; }}
@media print {{ body {{ margin: 0; }} .page {{ page-break-after: avoid; }} }}
</style>
</head>
<body>
<div class="page">
{svg_text}
</div>
</body>
</html>
"""


def embed_font_in_svg(svg_text: str, texts: list[str]) -> tuple[str, str | None]:
    """Subset a system CJK font to the used characters and base64-embed it."""
    try:
        from fontTools import subset
    except Exception:
        return svg_text, "fonttools 不可用，跳过 --embed-font"
    font_path = FONT_NOTO if FONT_NOTO.exists() else FONT_REGULAR
    if not font_path.exists():
        return svg_text, "找不到可嵌入的字体文件，跳过 --embed-font"
    chars = "".join(dict.fromkeys("".join(texts)))
    if not chars:
        return svg_text, None
    tmp_font = None
    try:
        options = subset.Options()
        options.flavor = None
        options.layout_features = ["*"]
        options.name_IDs = ["*"]
        options.notdef_outline = True
        font = subset.load_font(str(font_path), options)
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(text=chars)
        subsetter.subset(font)
        fd, tmp_name = tempfile.mkstemp(suffix=".ttf")
        os.close(fd)
        tmp_font = Path(tmp_name)
        subset.save_font(font, str(tmp_font), options)
        data = base64.b64encode(tmp_font.read_bytes()).decode("ascii")
    except Exception as exc:
        return svg_text, f"--embed-font 失败，已跳过硬嵌：{exc}"
    finally:
        if tmp_font:
            tmp_font.unlink(missing_ok=True)
    face = (
        "@font-face { font-family: 'DiagramEmbed'; "
        f"src: url(data:font/ttf;base64,{data}) format('truetype'); "
        "font-weight: 100 900; font-style: normal; }\n"
    )
    if "</style>" in svg_text:
        svg_text = svg_text.replace("</style>", face + "</style>", 1)
    return svg_text, None


class OutputTransaction:
    """Write all artifacts to a temp dir, then atomically replace the target files."""

    def __init__(self, out_dir: Path) -> None:
        self.out_dir = out_dir
        out_dir.parent.mkdir(parents=True, exist_ok=True)
        self.tmp_dir = Path(tempfile.mkdtemp(prefix=".diagram-draw-", dir=str(out_dir.parent)))
        self.files: dict[str, Path] = {}

    def path(self, name: str) -> Path:
        target = self.tmp_dir / name
        self.files[name] = target
        return target

    def write_text(self, name: str, text: str) -> Path:
        target = self.path(name)
        target.write_text(text, encoding="utf-8")
        return target

    def write_bytes(self, name: str, data: bytes) -> Path:
        target = self.path(name)
        target.write_bytes(data)
        return target

    def commit(self) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        for name, temp_path in self.files.items():
            final = self.out_dir / name
            os.replace(temp_path, final)
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def abort(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)
