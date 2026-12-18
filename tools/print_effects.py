"""The print look every asset shares: misregistered CMY plates, halftone dots, registration marks,
speed lines, die-cut stickers and the dimension-hopping glitch burst, all as plain SVG strings"""

import math
import random

from lettering import format_coordinate, text_path

INK = "#0b0a10"
PAPER = "#f3ecdc"
MAGENTA = "#ff2e7e"
CYAN = "#1fe0ff"
YELLOW = "#ffe03a"
ACID = "#c8ff2e"
VIOLET = "#7a3dff"

# Everything stays still except short glitch bursts: hard cuts, no tweening, no idle jitter
SHARED_STYLE = """
.blink { animation: blink 1s steps(1) infinite; }
@keyframes blink { 0% { opacity: 1; } 50% { opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .blink, .glitch-layer, .glitch-host, .slide { animation: none !important; } }
"""

PIXEL_PATTERNS = "".join(
    f'<pattern id="pixels-{name}" width="9" height="9" patternUnits="userSpaceOnUse">'
    f'<rect width="7" height="7" fill="{color}"/></pattern>'
    for name, color in (("acid", "#c8ff2e"), ("cyan", "#1fe0ff"), ("magenta", "#ff2e7e"), ("paper", "#f3ecdc"))
) + (
    '<pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">'
    '<rect width="4" height="2" fill="#0b0a10" opacity="0.55"/></pattern>'
)

# Keyframes collected while an asset is built, flushed into that asset's <style> by svg_document
pending_glitch_styles = []

GRAIN_FILTER = """
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="noise"/>
  <feColorMatrix in="noise" type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.92  0 0 0 0 0.86  0 0 0 0.9 -0.42"/>
</filter>
"""


def svg_document(width_pixels, height_pixels, body, definitions="", extra_style="", title="", description=""):
    document = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width_pixels}" height="{height_pixels}" '
        f'viewBox="0 0 {width_pixels} {height_pixels}" role="img" aria-labelledby="title description">'
        f'<title id="title">{title}</title><desc id="description">{description}</desc>'
        f"<style>{SHARED_STYLE}{''.join(pending_glitch_styles)}{extra_style}</style>"
        f"<defs>{GRAIN_FILTER}{PIXEL_PATTERNS}{definitions}</defs>{body}</svg>"
    )
    pending_glitch_styles.clear()
    return document


def points_attribute(points):
    return " ".join(f"{format_coordinate(x)},{format_coordinate(y)}" for x, y in points)


def halftone_field(left, top, width, height, spacing, color, radius_at, angle_degrees=15.0, seed=1):
    """Dots on a rotated screen, sized by radius_at(u, v) with u, v in 0..1 across the field (zero radius skips the dot)"""
    angle = math.radians(angle_degrees)
    cosine, sine = math.cos(angle), math.sin(angle)
    center_x, center_y = left + width / 2, top + height / 2
    reach = math.hypot(width, height) / 2 + spacing
    circles = []
    step_count = int(reach * 2 / spacing) + 1
    for row in range(step_count):
        for column in range(step_count):
            local_x = -reach + column * spacing
            local_y = -reach + row * spacing
            x = center_x + local_x * cosine - local_y * sine
            y = center_y + local_x * sine + local_y * cosine
            if not (left <= x <= left + width and top <= y <= top + height):
                continue
            radius = radius_at((x - left) / width, (y - top) / height)
            if radius > 0.35:
                circles.append(f'<circle cx="{format_coordinate(x)}" cy="{format_coordinate(y)}" r="{format_coordinate(radius)}"/>')
    return f'<g fill="{color}">{"".join(circles)}</g>'


def registration_mark(center_x, center_y, radius=13, color=PAPER, opacity=0.7):
    return (
        f'<g stroke="{color}" stroke-width="1.6" fill="none" opacity="{opacity}">'
        f'<circle cx="{center_x}" cy="{center_y}" r="{radius}"/>'
        f'<circle cx="{center_x}" cy="{center_y}" r="{radius * 0.45:.1f}" fill="{color}"/>'
        f'<path d="M{center_x - radius * 1.7:.1f} {center_y}H{center_x + radius * 1.7:.1f}M{center_x} {center_y - radius * 1.7:.1f}V{center_y + radius * 1.7:.1f}"/>'
        "</g>"
    )


def speed_lines(focus_x, focus_y, inner_radius, outer_radius, count, color, seed=3, opacity=0.55):
    """Thin wedges bursting from a focus point, comic-panel impact lines"""
    generator = random.Random(seed)
    wedges = []
    for index in range(count):
        angle = (index + generator.uniform(-0.35, 0.35)) / count * math.tau
        spread = generator.uniform(0.004, 0.016)
        start = inner_radius * generator.uniform(0.9, 1.4)
        points = [
            (focus_x + math.cos(angle) * start, focus_y + math.sin(angle) * start),
            (focus_x + math.cos(angle - spread) * outer_radius, focus_y + math.sin(angle - spread) * outer_radius),
            (focus_x + math.cos(angle + spread) * outer_radius, focus_y + math.sin(angle + spread) * outer_radius),
        ]
        wedges.append(f'<polygon points="{points_attribute(points)}"/>')
    return f'<g fill="{color}" opacity="{opacity}">{"".join(wedges)}</g>'


def misprinted_lettering(text, font_role, size_pixels, x_pixels, baseline_pixels, fill=PAPER, outline=INK,
                         outline_width=7, plates=((CYAN, -7, -4), (MAGENTA, 6, 5)), anchor="start",
                         tracking_em=0.0, plate_opacity=1.0):
    """The same letters printed several times, each colour plate slightly off register, the key plate on top"""
    path_data, width_pixels = text_path(text, font_role, size_pixels, x_pixels, baseline_pixels, anchor, tracking_em)
    layers = []
    for plate_color, offset_x, offset_y in plates:
        layers.append(
            f'<path d="{path_data}" fill="{plate_color}" opacity="{plate_opacity}" '
            f'transform="translate({offset_x} {offset_y})"/>'
        )
    if outline_width:
        layers.append(
            f'<path d="{path_data}" fill="{outline}" stroke="{outline}" stroke-width="{outline_width}" stroke-linejoin="round"/>'
        )
    layers.append(f'<path d="{path_data}" fill="{fill}"/>')
    return "".join(layers), path_data, width_pixels


def plain_lettering(text, font_role, size_pixels, x_pixels, baseline_pixels, fill, anchor="start", tracking_em=0.0, extra=""):
    path_data, width_pixels = text_path(text, font_role, size_pixels, x_pixels, baseline_pixels, anchor, tracking_em)
    return f'<path d="{path_data}" fill="{fill}" {extra}/>', width_pixels


def die_cut_sticker(shape_points, fill, label_markup, shadow_offset=(6, 7), border=PAPER, border_width=9, rotation=0.0,
                    pivot=(0, 0)):
    """A sticker: hard ink shadow, white die-cut margin, colour face, label on top"""
    points = points_attribute(shape_points)
    shadow_x, shadow_y = shadow_offset
    return (
        f'<g transform="rotate({rotation:.2f} {pivot[0]:.1f} {pivot[1]:.1f})">'
        f'<polygon points="{points}" fill="{INK}" stroke="{INK}" stroke-width="{border_width + 4}" stroke-linejoin="round" '
        f'transform="translate({shadow_x} {shadow_y})"/>'
        f'<polygon points="{points}" fill="{border}" stroke="{border}" stroke-width="{border_width}" stroke-linejoin="round"/>'
        f'<polygon points="{points}" fill="{fill}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
        f"{label_markup}</g>"
    )


def scribbled_arrow(points, color, width=4.5):
    """A marker arrow through the given points (a smooth quadratic chain) with a two-stroke head"""
    commands = [f"M{points[0][0]:.1f} {points[0][1]:.1f}"]
    for index in range(1, len(points) - 1, 2):
        control, end = points[index], points[index + 1]
        commands.append(f"Q{control[0]:.1f} {control[1]:.1f} {end[0]:.1f} {end[1]:.1f}")
    tip_x, tip_y = points[-1]
    before_x, before_y = points[-2]
    heading = math.atan2(tip_y - before_y, tip_x - before_x)
    head_length = 22
    head = ""
    for side in (-1, 1):
        wing_angle = heading + math.pi + side * 0.5
        head += f"M{tip_x:.1f} {tip_y:.1f}L{tip_x + math.cos(wing_angle) * head_length:.1f} {tip_y + math.sin(wing_angle) * head_length:.1f}"
    return (
        f'<path d="{"".join(commands)}{head}" fill="none" stroke="{color}" stroke-width="{width}" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )


FRAME_SECONDS = 2 / 24  # glitch frames held on twos


def burst_keyframes(name, frames, period_seconds):
    """frames: one dict of CSS declarations per frame of the burst (None = hidden); idle the rest of the period"""
    frame_percent = FRAME_SECONDS / period_seconds * 100
    steps = []
    for index, declarations in enumerate(frames):
        if declarations is None:
            steps.append(f"{index * frame_percent:.3f}% {{ opacity: 0; transform: translate(0, 0); }}")
        else:
            steps.append(f"{index * frame_percent:.3f}% {{ opacity: 1; {declarations} }}")
    steps.append(f"{len(frames) * frame_percent:.3f}%, 100% {{ opacity: 0; transform: translate(0, 0); }}")
    pending_glitch_styles.append(f"@keyframes {name} {{ {' '.join(steps)} }}")
    return name


def glitched(key, art_markup, box, delay_seconds, period_seconds=6.0, shape_path_data=None, shift_pixels=24,
             slice_count=4, pixel_fill="acid", plate_colors=(CYAN, MAGENTA), seed=1, invert_band=True,
             host_dropout=True):
    """Draws art_markup once (through <use>) and layers a short dimension-hopping burst on top of it:
    colour plates jumping apart, horizontal slices torn sideways, a pixelated frame from another style
    and a band of inverted colour, then everything snaps back and stays still until the next period"""
    generator = random.Random(seed)
    left, top, width, height = box
    timing = f"{period_seconds}s steps(1) {delay_seconds:.2f}s infinite"
    layers = [f'<defs><g id="{key}-art">{art_markup}</g>']
    if shape_path_data:
        layers.append(f'<path id="{key}-shape" d="{shape_path_data}"/>')
    layers.append("</defs>")

    # The original drops out for single frames, like a dropped signal
    host_frames = ["transform: translate(0, 0);", "transform: translate(0, 0);", None,
                   "transform: translate(-4px, 0);", None, "transform: translate(3px, 0);"]
    if not host_dropout:
        host_frames = ["transform: translate(0, 0);"] * 3 + ["transform: translate(-6px, 0);"] + ["transform: translate(0, 0);"] * 2
    host_keyframes = []
    frame_percent = FRAME_SECONDS / period_seconds * 100
    for index, declarations in enumerate(host_frames):
        host_keyframes.append(f"{index * frame_percent:.3f}% {{ {'opacity: 0;' if declarations is None else 'opacity: 1; ' + declarations} }}")
    host_keyframes.append(f"{len(host_frames) * frame_percent:.3f}%, 100% {{ opacity: 1; transform: translate(0, 0); }}")
    pending_glitch_styles.append(f"@keyframes {key}-host {{ {' '.join(host_keyframes)} }}")
    layers.append(f'<g class="glitch-host" style="animation: {key}-host {timing}"><use href="#{key}-art"/></g>')

    # Colour plates separating, the print misregistration pushed past the point of breaking
    if shape_path_data:
        for plate_index, plate_color in enumerate(plate_colors):
            direction = -1 if plate_index == 0 else 1
            frames = [f"transform: translate({direction * shift_pixels * factor:.0f}px, {direction * vertical:.0f}px);"
                      for factor, vertical in ((0.6, 2), (1.0, -3), (0.4, 4), (1.3, 0), (0.2, -2))] + [None]
            name = burst_keyframes(f"{key}-plate-{plate_index}", frames, period_seconds)
            layers.append(f'<g class="glitch-layer" opacity="0" style="animation: {name} {timing}">'
                          f'<use href="#{key}-shape" fill="{plate_color}" style="mix-blend-mode: screen"/></g>')

    # Torn slices: the same art seen through thin bands, pushed sideways
    for slice_index in range(slice_count):
        band_height = generator.uniform(0.06, 0.2) * height
        band_top = top + generator.uniform(0, height - band_height)
        clip_id = f"{key}-slice-{slice_index}"
        layers.append(f'<clipPath id="{clip_id}"><rect x="{left - 60:.0f}" y="{band_top:.1f}" width="{width + 120:.0f}" height="{band_height:.1f}"/></clipPath>')
        visible_frames = set(generator.sample(range(6), generator.choice([2, 3])))
        frames = [f"transform: translate({generator.choice([-1, 1]) * generator.uniform(0.4, 1.6) * shift_pixels:.0f}px, 0);"
                  if frame_index in visible_frames else None for frame_index in range(6)]
        name = burst_keyframes(f"{key}-slice-{slice_index}", frames, period_seconds)
        fill_markup = f'<use href="#{key}-art"/>'
        if shape_path_data and slice_index % 2 == 1:
            fill_markup = f'<use href="#{key}-shape" fill="url(#pixels-{pixel_fill})"/>'
        layers.append(f'<g class="glitch-layer" opacity="0" style="animation: {name} {timing}">'
                      f'<g clip-path="url(#{clip_id})">{fill_markup}</g></g>')

    # One whole frame drawn in another style: big pixels instead of ink
    if shape_path_data:
        name = burst_keyframes(f"{key}-pixels", [None, None, "transform: translate(6px, 0);", None, None, None], period_seconds)
        layers.append(f'<g class="glitch-layer" opacity="0" style="animation: {name} {timing}">'
                      f'<use href="#{key}-shape" fill="url(#pixels-{pixel_fill})"/></g>')

    # Inverted band and scanlines sweeping the burst
    if invert_band:
        band_top = top + generator.uniform(0.3, 0.6) * height
        band_height = generator.uniform(0.07, 0.13) * height
        name = burst_keyframes(f"{key}-invert", [None, None, None, "transform: translate(0, 0);", None, None], period_seconds)
        layers.append(f'<g class="glitch-layer" opacity="0" style="animation: {name} {timing}">'
                      f'<rect x="{left - 30:.0f}" y="{band_top:.0f}" width="{width + 60:.0f}" height="{band_height:.0f}" fill="#ffffff" style="mix-blend-mode: difference"/>'
                      f'<rect x="{left - 30:.0f}" y="{band_top:.0f}" width="{width + 60:.0f}" height="{band_height:.0f}" fill="url(#scanlines)"/></g>')

    # Loose blocks of colour, the debris of the tear
    blocks = []
    for _ in range(9):
        block_width = generator.uniform(10, 70)
        block_height = generator.uniform(4, 18)
        block_x = left + generator.uniform(-0.05, 1.0) * width
        block_y = top + generator.uniform(0, 1) * height
        block_color = generator.choice([CYAN, MAGENTA, ACID, PAPER, INK])
        blocks.append(f'<rect x="{block_x:.0f}" y="{block_y:.0f}" width="{block_width:.0f}" height="{block_height:.0f}" fill="{block_color}"/>')
    name = burst_keyframes(f"{key}-blocks", ["transform: translate(0, 0);", None, "transform: translate(-18px, 0);",
                                             "transform: translate(10px, 0);", None, None], period_seconds)
    layers.append(f'<g class="glitch-layer" opacity="0" style="animation: {name} {timing}">{"".join(blocks)}</g>')
    return "".join(layers)


# Street-punk layer: spray paint, hazard tape, barcodes, reticles and marker doodles over the print

def spray_splatter(center_x, center_y, radius, color, seed, drip_count=3, drip_length=60, outline=None):
    """A sprayed blob with satellite droplets and paint running down from its lower edge"""
    generator = random.Random(seed)
    blob = []
    point_count = 22
    for index in range(point_count):
        angle = index / point_count * math.tau
        reach = radius * generator.uniform(0.72, 1.12) if index % 2 else radius * generator.uniform(0.9, 1.0)
        if generator.random() < 0.18:
            reach *= 1.45
        blob.append((center_x + math.cos(angle) * reach, center_y + math.sin(angle) * reach))
    path = f"M{blob[0][0]:.1f} {blob[0][1]:.1f}"
    for index in range(1, point_count + 1):
        current = blob[index % point_count]
        previous = blob[index - 1]
        middle_x, middle_y = (previous[0] + current[0]) / 2, (previous[1] + current[1]) / 2
        path += f"Q{previous[0]:.1f} {previous[1]:.1f} {middle_x:.1f} {middle_y:.1f}"
    path += "Z"
    for _ in range(drip_count):
        drip_x = center_x + generator.uniform(-0.7, 0.7) * radius
        drip_width = generator.uniform(4, 9)
        length = drip_length * generator.uniform(0.4, 1.3)
        drip_top = center_y + radius * 0.4
        path += (f"M{drip_x - drip_width / 2:.1f} {drip_top:.1f}V{drip_top + length:.1f}"
                 f"a{drip_width / 2:.1f} {drip_width / 2:.1f} 0 0 0 {drip_width:.1f} 0V{drip_top:.1f}Z")
    droplets = []
    for _ in range(14):
        angle = generator.uniform(0, math.tau)
        distance = radius * generator.uniform(1.2, 2.4)
        droplets.append(f'<circle cx="{center_x + math.cos(angle) * distance:.1f}" cy="{center_y + math.sin(angle) * distance:.1f}" r="{generator.uniform(1.5, radius * 0.12 + 2):.1f}"/>')
    stroke = f' stroke="{outline}" stroke-width="4" stroke-linejoin="round"' if outline else ""
    return f'<g fill="{color}"><path d="{path}"{stroke}/>{"".join(droplets)}</g>'


def hazard_tape(x_pixels, y_pixels, length_pixels, height_pixels, angle_degrees, label_markup="", stripe_color=YELLOW,
                key="hazard"):
    """Yellow and black warning tape with an optional label panel in the middle"""
    stripe_width = height_pixels * 0.9
    stripes = "".join(
        f'<polygon points="{offset:.1f},{height_pixels} {offset + stripe_width / 2:.1f},{height_pixels} '
        f'{offset + stripe_width / 2 + height_pixels:.1f},0 {offset + height_pixels:.1f},0" fill="{INK}"/>'
        for offset in [index * stripe_width - height_pixels for index in range(int(length_pixels / stripe_width) + 3)]
    )
    return (
        f'<g transform="translate({x_pixels} {y_pixels}) rotate({angle_degrees})">'
        f'<clipPath id="{key}-clip"><rect width="{length_pixels}" height="{height_pixels}"/></clipPath>'
        f'<rect width="{length_pixels}" height="{height_pixels}" fill="{INK}" transform="translate(5 6)"/>'
        f'<rect width="{length_pixels}" height="{height_pixels}" fill="{stripe_color}"/>'
        f'<g clip-path="url(#{key}-clip)">{stripes}</g>'
        f'<rect width="{length_pixels}" height="{height_pixels}" fill="none" stroke="{INK}" stroke-width="3"/>'
        f"{label_markup}</g>"
    )


def barcode(x_pixels, y_pixels, width_pixels, height_pixels, seed, color=INK):
    generator = random.Random(seed)
    bars = []
    cursor = x_pixels
    while cursor < x_pixels + width_pixels:
        bar_width = generator.choice([1.5, 1.5, 3, 4.5])
        bars.append(f'<rect x="{cursor:.1f}" y="{y_pixels}" width="{bar_width}" height="{height_pixels}"/>')
        cursor += bar_width + generator.choice([1.5, 3, 3])
    return f'<g fill="{color}">{"".join(bars)}</g>'


def crosshair(center_x, center_y, radius, color, stroke_width=3.5):
    gap = radius * 0.35
    return (
        f'<g stroke="{color}" stroke-width="{stroke_width}" fill="none" stroke-linecap="square">'
        f'<circle cx="{center_x}" cy="{center_y}" r="{radius}"/>'
        f'<circle cx="{center_x}" cy="{center_y}" r="{radius * 0.12:.1f}" fill="{color}"/>'
        f'<path d="M{center_x - radius * 1.45:.1f} {center_y}H{center_x - gap:.1f}M{center_x + gap:.1f} {center_y}H{center_x + radius * 1.45:.1f}'
        f'M{center_x} {center_y - radius * 1.45:.1f}V{center_y - gap:.1f}M{center_x} {center_y + gap:.1f}V{center_y + radius * 1.45:.1f}"/>'
        "</g>"
    )


def marker_doodle(kind, center_x, center_y, size, color, rotation=0.0, stroke_width=5):
    """Quick marker marks: star, crown, x, lightning bolt"""
    if kind == "star":
        points = []
        for index in range(10):
            angle = index / 10 * math.tau - math.pi / 2
            reach = size if index % 2 == 0 else size * 0.42
            points.append((center_x + math.cos(angle) * reach, center_y + math.sin(angle) * reach))
        path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"
    elif kind == "crown":
        half = size
        path = (f"M{center_x - half:.1f} {center_y + half * 0.5:.1f}L{center_x - half:.1f} {center_y - half * 0.5:.1f}"
                f"L{center_x - half * 0.45:.1f} {center_y:.1f}L{center_x:.1f} {center_y - half * 0.8:.1f}"
                f"L{center_x + half * 0.45:.1f} {center_y:.1f}L{center_x + half:.1f} {center_y - half * 0.5:.1f}"
                f"L{center_x + half:.1f} {center_y + half * 0.5:.1f}Z")
    elif kind == "x":
        path = (f"M{center_x - size:.1f} {center_y - size:.1f}L{center_x + size:.1f} {center_y + size:.1f}"
                f"M{center_x + size:.1f} {center_y - size * 0.9:.1f}L{center_x - size * 0.9:.1f} {center_y + size:.1f}")
    else:
        path = (f"M{center_x + size * 0.2:.1f} {center_y - size:.1f}L{center_x - size * 0.45:.1f} {center_y + size * 0.1:.1f}"
                f"L{center_x + size * 0.1:.1f} {center_y + size * 0.1:.1f}L{center_x - size * 0.25:.1f} {center_y + size:.1f}"
                f"L{center_x + size * 0.5:.1f} {center_y - size * 0.2:.1f}L{center_x:.1f} {center_y - size * 0.2:.1f}Z")
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{stroke_width}" stroke-linejoin="round" '
            f'stroke-linecap="round" transform="rotate({rotation} {center_x:.1f} {center_y:.1f})"/>')
