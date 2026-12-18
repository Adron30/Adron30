"""Turns text into SVG path data, so the artwork never depends on fonts installed on the viewer's machine
(GitHub serves README SVGs as images: no web fonts, no scripts, only what the file draws itself)"""

from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIRECTORY = Path(__file__).resolve().parent.parent / "fonts"

FONT_FILES = {
    "display": "Anton-Regular.ttf",
    "block": "DelaGothicOne-Regular.ttf",
    "graffiti": "SedgwickAve-Regular.ttf",
    "marker": "PermanentMarker-Regular.ttf",
    "mono": "SpaceMono-Regular.ttf",
    "mono_bold": "SpaceMono-Bold.ttf",
}

loaded_fonts = {}


def load_font(font_role):
    if font_role not in loaded_fonts:
        loaded_fonts[font_role] = TTFont(FONT_DIRECTORY / FONT_FILES[font_role])
    return loaded_fonts[font_role]


def format_coordinate(value):
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def measure_text(text, font_role, size_pixels, tracking_em=0.0):
    font = load_font(font_role)
    character_map = font.getBestCmap()
    horizontal_metrics = font["hmtx"]
    scale = size_pixels / font["head"].unitsPerEm
    advance_units = sum(horizontal_metrics[character_map.get(ord(character), ".notdef")][0] for character in text)
    return advance_units * scale + tracking_em * size_pixels * max(len(text) - 1, 0)


def text_path(text, font_role, size_pixels, x_pixels=0.0, baseline_pixels=0.0, anchor="start", tracking_em=0.0):
    """Path data for `text` with its baseline at `baseline_pixels`; returns (path_data, width_pixels)"""
    font = load_font(font_role)
    glyph_set = font.getGlyphSet()
    character_map = font.getBestCmap()
    horizontal_metrics = font["hmtx"]
    scale = size_pixels / font["head"].unitsPerEm
    width_pixels = measure_text(text, font_role, size_pixels, tracking_em)

    cursor_pixels = x_pixels
    if anchor == "middle":
        cursor_pixels -= width_pixels / 2
    elif anchor == "end":
        cursor_pixels -= width_pixels

    pen = SVGPathPen(glyph_set, ntos=format_coordinate)
    for character in text:
        glyph_name = character_map.get(ord(character), ".notdef")
        if glyph_name == ".notdef":
            print(f"  missing glyph {character!r} in {font_role} ({text!r})")
        placed_pen = TransformPen(pen, (scale, 0, 0, -scale, cursor_pixels, baseline_pixels))
        glyph_set[glyph_name].draw(placed_pen)
        cursor_pixels += horizontal_metrics[glyph_name][0] * scale + tracking_em * size_pixels
    return pen.getCommands(), width_pixels
