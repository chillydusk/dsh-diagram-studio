"""Real-font measurement, CJK line breaking, and box fitting.

The renderer never estimates character widths.  Every wrap and font-size
decision goes through Pillow's font metrics, so the same blueprint produces the
same line breaks on a machine with the same font.
"""

from __future__ import annotations

import html
import os
import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont


def _first_existing(paths: list[Path]) -> Path:
    for path in paths:
        if path.exists():
            return path
    return paths[0]


if sys.platform == "win32":
    _regular = [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "msyh.ttc",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "simhei.ttf",
    ]
    _bold = [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "msyhbd.ttc",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "simhei.ttf",
    ]
    _noto = [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "NotoSansSC-VF.ttf"]
elif sys.platform == "darwin":
    _regular = [
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/System/Library/Fonts/STHeiti Medium.ttc"),
        Path("/Library/Fonts/Arial Unicode.ttf"),
    ]
    _bold = _regular
    _noto = [Path("/System/Library/Fonts/NotoSansCJK-Regular.ttc")]
else:
    _regular = [
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    _bold = _regular
    _noto = [Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")]

FONT_REGULAR = _first_existing(_regular)
FONT_BOLD = _first_existing(_bold)
FONT_FALLBACK = _first_existing(_regular)
FONT_NOTO = _first_existing(_noto)

TOKEN_RE = re.compile(r"[A-Za-z0-9_.:+/%#@-]+|[\u4e00-\u9fff]|\s+|[^\s]")
CLOSING = set("，。；：、）】》”’！？,.;:)]}%")
OPENING = set("（【《“‘([{")
GENERIC_FAMILIES = {
    "serif",
    "sans-serif",
    "monospace",
    "cursive",
    "fantasy",
    "system-ui",
    "ui-sans-serif",
    "ui-serif",
    "ui-monospace",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def css_font_list(value: str) -> str:
    parts: list[str] = []
    for part in str(value).split(","):
        part = part.strip()
        if not part:
            continue
        parts.append(part if part.lower() in GENERIC_FAMILIES else f'"{part}"')
    return ", ".join(parts)


def available_font() -> Path:
    for path in (FONT_REGULAR, FONT_FALLBACK, FONT_NOTO):
        if path.exists():
            return path
    return FONT_REGULAR


@lru_cache(maxsize=256)
def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    size = max(1, int(round(size)))
    candidates = (FONT_BOLD, FONT_REGULAR, FONT_FALLBACK, FONT_NOTO) if bold else (
        FONT_REGULAR,
        FONT_FALLBACK,
        FONT_NOTO,
    )
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size, index=0)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


def measure(text: str, size: float, bold: bool = False) -> float:
    return float(load_font(size, bold).getlength(str(text)))


def metrics(size: float, bold: bool = False) -> tuple[int, int]:
    return load_font(size, bold).getmetrics()


def _split_long_token(token: str, max_width: float, size: int, bold: bool) -> list[str]:
    if measure(token, size, bold) <= max_width:
        return [token]
    out: list[str] = []
    current = ""
    for char in token:
        candidate = current + char
        if current and measure(candidate, size, bold) > max_width:
            out.append(current)
            current = char
        else:
            current = candidate
    if current:
        out.append(current)
    return out


def wrap(text: str, max_width: float, size: float, bold: bool = False) -> list[str]:
    """Greedy wrap with closing-punctuation and opening-punctuation rules."""
    if max_width <= 1:
        return [str(text)]
    size_i = max(1, int(round(size)))
    lines: list[str] = []
    for paragraph in str(text).split("\n"):
        if not paragraph:
            lines.append("")
            continue
        tokens = TOKEN_RE.findall(paragraph)
        current = ""
        for token in tokens:
            if token.isspace():
                if current and not current.endswith(" "):
                    current += " "
                continue
            pieces = _split_long_token(token, max_width, size_i, bold)
            for piece in pieces:
                candidate = current + piece
                if current.strip() and measure(candidate.rstrip(), size_i, bold) > max_width:
                    if piece in CLOSING:
                        current = candidate
                        continue
                    stripped = current.rstrip()
                    if stripped and stripped[-1] in OPENING and len(stripped) > 1:
                        lines.append(stripped[:-1])
                        current = stripped[-1] + piece
                    else:
                        lines.append(stripped)
                        current = piece
                else:
                    current = candidate
        if current:
            lines.append(current.rstrip())
    return lines or [""]


@dataclass
class TextBlock:
    size: int
    lines: list[str]
    sub_size: int
    sub_lines: list[str]
    line_height: float
    sub_height: float
    gap: float
    total_height: float
    overflow: bool = False

    def all_lines(self) -> list[tuple[str, int, bool]]:
        out: list[tuple[str, int, bool]] = [(line, self.size, True) for line in self.lines]
        out += [(line, self.sub_size, False) for line in self.sub_lines]
        return out


def fit_text(
    label: str,
    box_w: float,
    box_h: float,
    *,
    max_size: int = 34,
    min_size: int = 12,
    sublabel: str | None = None,
    max_sub_size: int | None = None,
    padding: float = 16,
    bold: bool = True,
) -> TextBlock:
    inner_w = max(8.0, box_w - padding * 2)
    inner_h = max(8.0, box_h - padding * 2)
    for size in range(max_size, min_size - 1, -1):
        lines = wrap(label, inner_w, size, bold)
        sub_size = max(min_size, min(max_sub_size or round(size * 0.62), round(size * 0.62)))
        sub_lines = wrap(sublabel, inner_w, sub_size, False) if sublabel else []
        line_h = size * 1.28
        sub_h = sub_size * 1.28
        gap = 7.0 if sub_lines else 0.0
        total = len(lines) * line_h + gap + len(sub_lines) * sub_h
        widest = max((measure(line, size, bold) for line in lines), default=0.0)
        widest_sub = max((measure(line, sub_size, False) for line in sub_lines), default=0.0)
        if widest <= inner_w and widest_sub <= inner_w and total <= inner_h:
            return TextBlock(size, lines, sub_size, sub_lines, line_h, sub_h, gap, total)
    size = min_size
    lines = wrap(label, inner_w, size, bold)
    sub_size = max(min_size, max_sub_size or round(size * 0.62))
    sub_lines = wrap(sublabel, inner_w, sub_size, False) if sublabel else []
    line_h = size * 1.28
    sub_h = sub_size * 1.28
    gap = 7.0 if sub_lines else 0.0
    total = len(lines) * line_h + gap + len(sub_lines) * sub_h
    return TextBlock(size, lines, sub_size, sub_lines, line_h, sub_h, gap, total, overflow=True)


def baseline_for(center_y: float, ascent: float, descent: float) -> float:
    return center_y + (ascent - descent) / 2
