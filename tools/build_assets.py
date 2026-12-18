"""Builds every SVG in assets/ for the profile README: python tools/build_assets.py"""

import math
import random
from pathlib import Path

from lettering import load_font, measure_text, text_path
from print_effects import (
    ACID, CYAN, INK, MAGENTA, PAPER, VIOLET, YELLOW, barcode, crosshair, die_cut_sticker, glitched, hazard_tape,
    marker_doodle, spray_splatter, halftone_field, misprinted_lettering,
    plain_lettering, points_attribute, registration_mark, scribbled_arrow, speed_lines, svg_document,
)

ANTON_CAP_HEIGHT_EM = load_font("display")["OS/2"].sCapHeight / load_font("display")["head"].unitsPerEm
ASSET_DIRECTORY = Path(__file__).resolve().parent.parent / "assets"
CANVAS_WIDTH = 1280


def write_asset(file_name, markup):
    (ASSET_DIRECTORY / file_name).write_text(markup, encoding="utf-8")
    print(f"{file_name:<26} {len(markup.encode()) / 1024:7.1f} KB")


def edge_label(text, x_pixels, baseline_pixels, color=PAPER, opacity=0.55, size_pixels=13, anchor="start"):
    markup, _ = plain_lettering(text, "mono_bold", size_pixels, x_pixels, baseline_pixels, color, anchor,
                                tracking_em=0.12, extra=f'opacity="{opacity}"')
    return markup


def build_hero():
    height = 600
    body = [f'<rect width="{CANVAS_WIDTH}" height="{height}" fill="{INK}"/>']

    # Cyan dot screen bleeding in from the top left, dots shrinking toward the centre
    body.append(halftone_field(0, 0, 760, 420, 15, CYAN,
                               lambda u, v: 6.2 * max(0.0, 1 - math.hypot(u * 1.1, v * 1.25)) ** 1.2, angle_degrees=22))

    # The tilted magenta slab the name is printed over, with its own ink speed lines and dot shading
    slab = [(0, 230), (CANVAS_WIDTH, 60), (CANVAS_WIDTH, 360), (0, 560)]
    body.append(f'<clipPath id="slab-clip"><polygon points="{points_attribute(slab)}"/></clipPath>')
    body.append(f'<polygon points="{points_attribute(slab)}" fill="{MAGENTA}"/>')
    body.append('<g clip-path="url(#slab-clip)">')
    body.append(speed_lines(470, 330, 120, 1500, 90, INK, seed=11, opacity=0.5))
    body.append(halftone_field(0, 60, CANVAS_WIDTH, 500, 12, "#b0124f",
                               lambda u, v: 4.6 * max(0.0, u - 0.35) ** 0.8, angle_degrees=45))
    body.append("</g>")
    body.append(f'<polygon points="{points_attribute(slab)}" fill="none" stroke="{INK}" stroke-width="6"/>')

    # Broken-glass shards cutting across the slab edges
    shards = [
        ([(860, 96), (1010, 40), (952, 168)], CYAN),
        ([(742, 62), (816, 30), (796, 104)], YELLOW),
        ([(1196, 300), (1262, 270), (1240, 352)], ACID),
    ]
    for shard_points, shard_color in shards:
        body.append(f'<polygon points="{points_attribute(shard_points)}" fill="{shard_color}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
        hatch_x = sum(x for x, _ in shard_points) / 3
        hatch_y = sum(y for _, y in shard_points) / 3
        body.append(f'<path d="M{hatch_x - 18:.0f} {hatch_y + 10:.0f}l30 -22M{hatch_x - 8:.0f} {hatch_y + 18:.0f}l30 -22" stroke="{INK}" stroke-width="3"/>')

    # Spray paint under everything: a lime burst behind the handle, magenta paint running off the slab
    body.append(spray_splatter(1000, 300, 70, ACID, seed=4, drip_count=4, drip_length=90))
    body.append(spray_splatter(612, 530, 40, MAGENTA, seed=9, drip_count=3, drip_length=40))

    # The handle, tilted, printed off register; every few seconds it tears apart like a signal from another dimension
    name_plates = ((CYAN, -12, -6), (YELLOW, 11, 8))
    handle_markup, handle_shape, handle_width = misprinted_lettering("ADRON", "display", 262, 60, 470, outline_width=10,
                                                                     plates=name_plates)
    number_markup, number_shape, number_width = misprinted_lettering("30", "block", 196, 60 + handle_width + 18, 470,
                                                                     fill=YELLOW, outline_width=10,
                                                                     plates=((MAGENTA, -12, -6), (CYAN, 11, 8)))
    body.append(f'<g transform="rotate(-6 60 470)">')
    body.append(glitched("handle", handle_markup + number_markup, (44, 200, handle_width + number_width + 50, 290),
                         delay_seconds=1.4, period_seconds=5.5, shape_path_data=handle_shape + number_shape,
                         shift_pixels=32, slice_count=6, seed=3))
    body.append(crosshair(60 + handle_width + 18 + number_width / 2, 395, 54, PAPER, stroke_width=4))
    body.append("</g>")

    # Spray tag across the slab
    tag_path, tag_width = text_path("no cloud.", "graffiti", 74, 0, 0)
    tag_markup = (
        f'<path d="{tag_path}" fill="{INK}" stroke="{INK}" stroke-width="12" stroke-linejoin="round" transform="translate(6 7)"/>'
        f'<path d="{tag_path}" fill="{INK}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
        f'<path d="{tag_path}" fill="{ACID}" stroke="{ACID}" stroke-width="3" stroke-linejoin="round"/>'
    )
    body.append(f'<g transform="translate(742 480) rotate(-8)">'
                + glitched("tag", tag_markup, (-10, -60, tag_width + 30, 80), delay_seconds=4.1, period_seconds=7.0,
                           shape_path_data=tag_path, shift_pixels=16, slice_count=3, pixel_fill="magenta", seed=8,
                           invert_band=False)
                + "</g>")

    # Marker doodles
    body.append(marker_doodle("crown", 132, 196, 34, YELLOW, rotation=-14))
    body.append(marker_doodle("bolt", 1210, 410, 30, CYAN, rotation=14, stroke_width=4.5))
    body.append(marker_doodle("x", 820, 120, 13, MAGENTA, stroke_width=6))

    # Hazard tape across the top left corner
    caption_text = "COMPUTER ENGINEERING // LA SALLE // BCN"
    caption_width = measure_text(caption_text, "mono_bold", 17, 0.04)
    caption_label = (f'<rect x="150" y="6" width="{caption_width + 28:.0f}" height="30" fill="{INK}"/>'
                     + plain_lettering(caption_text, "mono_bold", 17, 164, 27, YELLOW, tracking_em=0.04)[0])
    body.append(hazard_tape(-40, 88, caption_width + 420, 42, -4, caption_label, key="caption-tape"))

    # Round sticker: on-device AI
    sticker_center_x, sticker_center_y, sticker_radius = 1112, 182, 88
    circle_points = [(sticker_center_x + math.cos(step / 40 * math.tau) * sticker_radius,
                      sticker_center_y + math.sin(step / 40 * math.tau) * sticker_radius) for step in range(40)]
    sticker_lines = [
        plain_lettering("ON-DEVICE", "display", 40, sticker_center_x, sticker_center_y - 6, INK, anchor="middle")[0],
        plain_lettering("AI", "display", 64, sticker_center_x, sticker_center_y + 52, INK, anchor="middle")[0],
        plain_lettering("RUNS ON YOUR MAC", "mono_bold", 11, sticker_center_x, sticker_center_y - 48, INK, anchor="middle", tracking_em=0.1)[0],
    ]
    body.append(die_cut_sticker(circle_points, CYAN, "".join(sticker_lines), rotation=12, pivot=(sticker_center_x, sticker_center_y)))

    # Tape strip with the stack
    tape_text = "SWIFT 6 · METAL · MLX · C · PIC18 ASM"
    tape_width = measure_text(tape_text, "mono_bold", 20, 0.06) + 60
    tape_label, _ = plain_lettering(tape_text, "mono_bold", 20, 30, 33, INK, tracking_em=0.06)
    tape_edge = "".join(f"L{x} {0 if index % 2 else 5}" for index, x in enumerate(range(0, int(tape_width) + 10, 10)))
    body.append(
        f'<g transform="translate({CANVAS_WIDTH - tape_width - 48:.0f} 516) rotate(-3)">'
        f'<path d="M0 5{tape_edge}L{tape_width:.0f} 46L0 46Z" fill="{YELLOW}" opacity="0.94" stroke="{INK}" stroke-width="2.5"/>'
        f"{tape_label}</g>"
    )
    body.append(f'<g transform="translate(1040 444) rotate(-3)"><rect x="-8" y="-6" width="186" height="54" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
                + barcode(0, 0, 112, 30, seed=30)
                + plain_lettering("ADR-030", "mono_bold", 12, 0, 44, INK, tracking_em=0.1)[0]
                + plain_lettering("BCN", "display", 34, 170, 36, MAGENTA, anchor="end")[0] + "</g>")

    # Marker note with an arrow at the name
    note_markup, note_width = plain_lettering("builds the tools he can't find", "marker", 28, 430, 196, PAPER)
    body.append(f'<g transform="rotate(-5 430 196)">{note_markup}</g>')

    # Terminal prompt with a blinking block cursor
    prompt_markup, prompt_width = plain_lettering("~/adron30 > swift build -c release", "mono_bold", 19, 66, 580, PAPER)
    prompt_markup = prompt_markup.replace('fill="#f3ecdc"', f'fill="{PAPER}" opacity="0.85"')
    body.append(prompt_markup)
    body.append(f'<rect class="blink" x="{66 + prompt_width + 6:.0f}" y="562" width="12" height="22" fill="{ACID}"/>')

    # Printer's marks and slug lines around the trim
    for mark_x, mark_y in [(24, 24), (CANVAS_WIDTH - 24, 24), (24, height - 24), (CANVAS_WIDTH - 24, height - 24)]:
        body.append(registration_mark(mark_x, mark_y))
    body.append(edge_label("ADRON30 · ISSUE #01 · BARCELONA", CANVAS_WIDTH - 52, 30, anchor="end"))
    body.append(edge_label("FRAME 0024 · 24 FPS · SHOT ON TWOS", CANVAS_WIDTH - 52, height - 18, anchor="end"))

    body.append(f'<rect width="{CANVAS_WIDTH}" height="{height}" filter="url(#grain)" opacity="0.5"/>')
    write_asset("hero.svg", svg_document(
        CANVAS_WIDTH, height, "".join(body),
        title="Adron30",
        description="Punk comic-print banner: the handle Adron30 off register over a magenta slab, hazard tape, spray paint, a no cloud tag and stickers for on-device AI and the stack",
    ))


SECTIONS = [
    ("01", "WHOAMI", MAGENTA, "cat about.md"),
    ("02", "THE BENCH", CYAN, "ls ~/Personal --sort=daily-use"),
    ("03", "LOADOUT", ACID, "cat Package.swift"),
    ("04", "NOW", YELLOW, "tail -f now.log"),
    ("05", "SIGNAL", VIOLET, "ping adron30 -c 1"),
]


def build_section_header(number, title, color, command):
    height = 132
    title_size = 78
    title_width = measure_text(title, "display", title_size)
    tab_width = 112
    slab_right = tab_width + 40 + title_width + 56
    command_width = measure_text(f"> {command}", "mono_bold", 18, 0.02)
    slab_right = max(slab_right, tab_width + 40 + command_width + 40)
    slab = [(26, 30), (slab_right + 34, 22), (slab_right, 116), (8, 112)]
    title_color = PAPER if color in (MAGENTA, VIOLET) else INK
    plates = ((CYAN, -6, -3), (YELLOW, 5, 4)) if color == MAGENTA else ((MAGENTA, -6, -3), (CYAN, 5, 4))
    if color == VIOLET:
        plates = ((CYAN, -6, -3), (MAGENTA, 5, 4))
    body = [
        halftone_field(slab_right - 20, 18, CANVAS_WIDTH - slab_right + 20, 104, 14, color,
                       lambda u, v: 5.4 * max(0.0, 1 - u) ** 1.6 * (0.55 + 0.45 * math.sin(v * math.pi)), angle_degrees=30),
        f'<polygon points="{points_attribute(slab)}" fill="{INK}" transform="translate(8 8)"/>',
        f'<polygon points="{points_attribute(slab)}" fill="{color}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>',
        f'<polygon points="16,32 {tab_width + 8},30 {tab_width},112 8,112" fill="{INK}"/>',
        plain_lettering(number, "block", 46, 14 + tab_width / 2, 92, color, anchor="middle")[0],
    ]
    title_markup, title_shape, _ = misprinted_lettering(title, "display", title_size, tab_width + 34, 100,
                                                        fill=title_color, outline=INK, outline_width=6 if title_color == PAPER else 0,
                                                        plates=plates)
    body.append(glitched(f"title-{number}", title_markup, (tab_width + 20, 30, title_width + 40, 80),
                         delay_seconds=0.6 + int(number) * 1.1, period_seconds=6.5, shape_path_data=title_shape,
                         shift_pixels=18, slice_count=3, pixel_fill="cyan" if color != CYAN else "magenta", seed=int(number) * 5))
    command_markup, _ = plain_lettering(f"> {command}", "mono_bold", 18, slab_right - 12, 22, INK,
                                        anchor="end", tracking_em=0.02)
    body.append(
        f'<g transform="rotate(-1.5 {slab_right:.0f} 14)">'
        f'<rect x="{slab_right - command_width - 28:.0f}" y="2" width="{command_width + 32:.0f}" height="28" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
        f"{command_markup}</g>"
    )
    body.append(spray_splatter(slab_right + 70, 92, 13, ACID if color != ACID else MAGENTA, seed=int(number) * 13,
                               drip_count=2, drip_length=22))
    body.append(f'<g transform="translate({CANVAS_WIDTH - 210} 52)">{barcode(0, 0, 92, 24, seed=int(number))}</g>'
                .replace(f'fill="{INK}"', f'fill="{color}"'))
    body.append(plain_lettering(f"SEC-{number}", "mono_bold", 12, CANVAS_WIDTH - 210, 94, color, tracking_em=0.12)[0])
    body.append(crosshair(CANVAS_WIDTH - 50, 66, 16, color, stroke_width=3))
    file_name = f"section-{title.lower().replace(' ', '-')}.svg"
    write_asset(file_name, svg_document(CANVAS_WIDTH, height, "".join(body), title=f"{number} {title}",
                                        description=f"Section header {number}: {title}"))


def chip_row(labels, x_pixels, baseline_pixels, fill, text_color, size_pixels=15, gap_pixels=10, outline=INK):
    """Small stack labels in a row, each a slanted print block"""
    markup = []
    cursor = x_pixels
    for label in labels:
        label_width = measure_text(label, "mono_bold", size_pixels, 0.05)
        block_width = label_width + 22
        top = baseline_pixels - size_pixels - 8
        bottom = baseline_pixels + 9
        shape = [(cursor + 5, top), (cursor + block_width + 5, top), (cursor + block_width, bottom), (cursor, bottom)]
        markup.append(f'<polygon points="{points_attribute(shape)}" fill="{fill}" stroke="{outline}" stroke-width="2.5" stroke-linejoin="round"/>')
        markup.append(plain_lettering(label, "mono_bold", size_pixels, cursor + 13, baseline_pixels, text_color, tracking_em=0.05)[0])
        cursor += block_width + gap_pixels
    return "".join(markup), cursor - x_pixels


def text_block(lines, font_role, size_pixels, x_pixels, first_baseline_pixels, line_height_pixels, color, opacity=1.0):
    markup = []
    for index, line in enumerate(lines):
        markup.append(plain_lettering(line, font_role, size_pixels, x_pixels, first_baseline_pixels + index * line_height_pixels,
                                      color, extra=f'opacity="{opacity}"')[0])
    return "".join(markup)


def starburst(center_x, center_y, outer_radius, inner_radius, spikes, fill, seed=5):
    generator = random.Random(seed)
    points = []
    for index in range(spikes * 2):
        angle = index / (spikes * 2) * math.tau
        radius = outer_radius * generator.uniform(0.86, 1.08) if index % 2 == 0 else inner_radius
        points.append((center_x + math.cos(angle) * radius, center_y + math.sin(angle) * radius * 0.78))
    return (f'<polygon points="{points_attribute(points)}" fill="{INK}" transform="translate(6 7)"/>'
            f'<polygon points="{points_attribute(points)}" fill="{fill}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')


def panel_title(title, x_pixels, baseline_pixels, fill, outline, plates, epithet, epithet_color, size_pixels=104,
                glitch_delay_seconds=0.0, pixel_fill="acid"):
    """Big off-register title with its epithet scribbled just above it, like a chapter subtitle; the title glitches"""
    title_markup, title_shape, title_width = misprinted_lettering(title, "display", size_pixels, x_pixels, baseline_pixels, fill=fill,
                                                        outline=outline, outline_width=7 if outline else 0, plates=plates)
    epithet_baseline = baseline_pixels - size_pixels * ANTON_CAP_HEIGHT_EM - 16
    epithet_markup, _ = plain_lettering(epithet, "marker", 24, x_pixels + 4, epithet_baseline, epithet_color)
    cap_height = size_pixels * ANTON_CAP_HEIGHT_EM
    glitch_markup = glitched(f"panel-{title.lower()}", title_markup, (x_pixels - 10, baseline_pixels - cap_height - 10, title_width + 20, cap_height + 24),
                             delay_seconds=glitch_delay_seconds, period_seconds=8.0, shape_path_data=title_shape,
                             shift_pixels=22, slice_count=4, pixel_fill=pixel_fill, seed=len(title) * 7 + int(x_pixels))
    return glitch_markup + f'<g transform="rotate(-2.5 {x_pixels:.0f} {epithet_baseline:.0f})">{epithet_markup}</g>'


def build_bench_page():
    width, height = CANVAS_WIDTH, 866
    margin, half_gutter = 22, 9
    piclab_shift_pixels = 398  # the PICLab panel is drawn in its old page coordinates and lifted into row two

    def row_boundary(x):
        return 474 - x * 0.034

    right_edge, bottom_edge = width - margin, height - 46
    sirens_polygon = [(margin, margin), (right_edge, margin), (right_edge, row_boundary(right_edge) - half_gutter),
                      (margin, row_boundary(margin) - half_gutter)]
    piclab_polygon = [(margin, row_boundary(margin) + half_gutter), (right_edge, row_boundary(right_edge) + half_gutter),
                      (right_edge, bottom_edge), (margin, bottom_edge)]

    body = [f'<rect width="{width}" height="{height}" fill="{PAPER}"/>']
    panels = []

    def open_panel(panel_id, polygon, background):
        panels.append(polygon)
        return (f'<clipPath id="{panel_id}"><polygon points="{points_attribute(polygon)}"/></clipPath>'
                f'<g clip-path="url(#{panel_id})"><rect width="{width}" height="{height}" fill="{background}"/>')

    # Panel 1 · Sirens, full width: a diarized waveform running under the whole panel, one colour per speaker
    body.append(open_panel("panel-sirens", sirens_polygon, "#05202b"))
    body.append(halftone_field(560, 22, 720, 440, 13, "#0d4a5c", lambda u, v: 5.5 * (u * 0.6 + v * 0.4) ** 1.3, angle_degrees=20))
    generator = random.Random(21)
    speaker_colors = [CYAN, MAGENTA, YELLOW]
    speaker_turns = [(0, 13), (1, 9), (0, 6), (2, 11), (1, 7), (0, 10), (2, 8), (1, 12), (0, 9), (2, 7), (1, 10), (0, 8)]
    bar_x, bar_spacing, wave_center = 52, 10.6, 372
    amplitude = 0.5
    for speaker_index, bar_count in speaker_turns:
        for _ in range(bar_count):
            amplitude = min(1.0, max(0.12, amplitude + generator.uniform(-0.28, 0.28)))
            bar_height = 8 + amplitude * 74
            body.append(f'<rect x="{bar_x:.1f}" y="{wave_center - bar_height / 2:.1f}" width="6" height="{bar_height:.1f}" rx="1.5" fill="{speaker_colors[speaker_index]}"/>')
            bar_x += bar_spacing
        body.append(f'<rect x="{bar_x - 2:.1f}" y="322" width="1.6" height="100" fill="{PAPER}" opacity="0.35"/>')
    for label_index, (label, label_x) in enumerate([("SPEAKER 1 · 00:14", 52), ("SPEAKER 2 · 02:31", 248), ("SPEAKER 3 · 05:07", 432)]):
        body.append(f'<rect x="{label_x}" y="428" width="10" height="10" fill="{speaker_colors[label_index]}"/>')
        body.append(plain_lettering(label, "mono_bold", 13, label_x + 16, 438, PAPER, extra='opacity="0.75"')[0])
    body.append(panel_title("SIRENS", 52, 178, PAPER, INK, ((CYAN, -7, -4), (MAGENTA, 6, 5)), "the one that listens", MAGENTA, size_pixels=112, glitch_delay_seconds=0.9))
    body.append(text_block(["Records a lecture or a meeting and gives back",
                            "who said what, a summary and the tasks with",
                            "their dates, filed as Markdown where it belongs"], "mono", 18, 54, 220, 26, PAPER, 0.9))
    body.append(chip_row(["SWIFT 6", "WHISPERKIT", "SPEAKERKIT", "MLX"], 54, 312, CYAN, INK)[0])

    # What comes out the other end: a Markdown page, pinned at an angle
    note_lines = [("## Summary", "mono_bold", INK), ("- speaker turns, timestamped", "mono", INK),
                  ("- key points per topic", "mono", INK), ("## Tasks", "mono_bold", INK),
                  ("- [ ] problem set · due 22/12", "mono", MAGENTA), ("- [ ] read chapter 4", "mono", MAGENTA)]
    note_markup = [f'<rect x="4" y="6" width="300" height="214" fill="{INK}"/>',
                   f'<rect width="300" height="214" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>',
                   f'<rect width="300" height="34" fill="{CYAN}" stroke="{INK}" stroke-width="4"/>',
                   plain_lettering("lecture-2026-12-18.md", "mono_bold", 14, 14, 23, INK, tracking_em=0.02)[0]]
    for line_index, (line_text, line_font, line_color) in enumerate(note_lines):
        note_markup.append(plain_lettering(line_text, line_font, 14, 16, 62 + line_index * 26, line_color)[0])
    body.append(f'<g transform="translate(720 62) rotate(3)">{"".join(note_markup)}</g>')
    body.append(f'<g transform="rotate(-6 760 300)">{plain_lettering("filed for you", "marker", 24, 742, 304, ACID)[0]}</g>')

    body.append(starburst(1124, 150, 104, 80, 14, YELLOW))
    body.append(plain_lettering("3-7%", "display", 44, 1124, 150, INK, anchor="middle")[0])
    body.append(plain_lettering("WER", "mono_bold", 12, 1124, 168, INK, anchor="middle", tracking_em=0.12)[0])
    body.append(plain_lettering("ON LECTURES", "mono_bold", 10, 1124, 182, INK, anchor="middle", tracking_em=0.06)[0])
    body.append("</g>")

    # Panel 2 · PICLab, full width: logic-analyser traces scrolling past
    body.append(open_panel("panel-piclab", piclab_polygon, "#04120b"))
    body.append(f'<g transform="translate(0 {-piclab_shift_pixels})">')
    grid = "".join(f'<path d="M{x} 880V1240" stroke="{ACID}" stroke-width="1" opacity="0.12"/>' for x in range(22, 1280, 40))
    grid += "".join(f'<path d="M0 {y}H1280" stroke="{ACID}" stroke-width="1" opacity="0.12"/>' for y in range(904, 1240, 40))
    body.append(grid)
    trace_generator = random.Random(4)
    trace_names = ["RB0", "RC2", "RD7", "OSC"]
    for trace_index, trace_name in enumerate(trace_names):
        level_high = 952 + trace_index * 62
        level_low = level_high + 30
        x = 700
        level = trace_generator.random() > 0.5
        commands = [f"M{x} {level_high if level else level_low}"]
        while x < 2000:
            run = 40 if trace_name == "OSC" else trace_generator.choice([40, 80, 80, 120, 160])
            x += run
            commands.append(f"H{x}")
            level = not level
            commands.append(f"V{level_high if level else level_low}")
        trace_color = [ACID, CYAN, MAGENTA, YELLOW][trace_index]
        body.append(f'<g style="animation: scroll-trace {3 + trace_index * 0.4:.1f}s linear infinite" class="slide">'
                    f'<path d="{"".join(commands)}" fill="none" stroke="{trace_color}" stroke-width="3.2" stroke-linejoin="miter"/></g>')
        body.append(f'<rect x="676" y="{level_high - 8}" width="86" height="48" fill="#04120b"/>')
        body.append(plain_lettering(trace_name, "mono_bold", 16, 690, level_low + 2, trace_color)[0])
    body.append(f'<rect x="22" y="880" width="660" height="380" fill="#04120b"/>')
    body.append(panel_title("PICLAB", 52, 1030, ACID, INK, ((MAGENTA, -7, -4), (CYAN, 6, 5)), "the one that steps", PAPER, glitch_delay_seconds=7.0, pixel_fill="cyan"))
    body.append(text_block(["Xcode-style debugger for the PIC18F4321 on our",
                            "course test board: cycle-faithful simulator,",
                            "every pin live, registers, signals over time",
                            "and an optional real PICkit 3 mode"], "mono", 18, 54, 1072, 26, PAPER, 0.9))
    body.append(chip_row(["SWIFT", "SWIFTUI", "PIC18 ASM", "PICKIT 3"], 54, 1194, ACID, INK)[0])
    open_source_label, _ = plain_lettering("OPEN SOURCE", "display", 30, 500, 1000, INK, anchor="middle")
    open_source_shape = [(422, 964), (580, 958), (574, 1010), (428, 1014)]
    body.append(die_cut_sticker(open_source_shape, MAGENTA, open_source_label, rotation=-7, pivot=(500, 986), border_width=7, shadow_offset=(4, 5)))
    body.append("</g></g>")

    # Panel borders on top of everything, thick ink like a printed page
    for polygon in panels:
        body.append(f'<polygon points="{points_attribute(polygon)}" fill="none" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    body.append(edge_label("ADRON30 COMICS · THE BENCH · NATIVE, ON-DEVICE, OPEN WHERE IT CAN BE", margin, height - 16, color=INK, opacity=0.7))
    body.append(edge_label("PG. 02", right_edge, height - 16, color=INK, opacity=0.7, anchor="end"))
    body.append(f'<rect width="{width}" height="{height}" filter="url(#grain)" opacity="0.35"/>')

    write_asset("the-bench.svg", svg_document(
        width, height, "".join(body),
        extra_style="@keyframes scroll-trace { from { transform: translateX(0); } to { transform: translateX(-640px); } }",
        title="The bench: Sirens and PICLab",
        description="A comic page with two full-width panels: Sirens with a diarized waveform and its Markdown output, PICLab with logic-analyser traces",
    ))


LOADOUT_GROUPS = [
    ("apple platforms", ["SWIFT 6", "SWIFTUI", "APPKIT", "METAL", "CORE ML", "CORE AUDIO", "WIDGETKIT", "CALLKIT"], CYAN),
    ("on-device ai", ["MLX", "WHISPERKIT", "SPEAKERKIT", "LOCAL LLMS", "BENCHMARKS"], MAGENTA),
    ("audio + graphics", ["BEAT TRACKING", "STEM SEPARATION", "GLSL", "WEBGL2", "SHADERS"], YELLOW),
    ("close to the metal", ["C", "PIC18 ASM", "GAL / PLD", "TTL LOGIC", "VALGRIND", "GDB"], ACID),
    ("also in the bag", ["PYTHON", "JAVA", "SQL", "NETWORKS", "GIT"], PAPER),
]


def build_loadout():
    width, height = CANVAS_WIDTH, 560
    body = [
        f'<rect x="10" y="10" width="{width - 20}" height="{height - 20}" rx="34" fill="#17161f" stroke="{INK}" stroke-width="6"/>',
        halftone_field(10, 10, width - 20, height - 20, 16, "#25233a", lambda u, v: 3.2 * (1 - abs(u - 0.5) * 1.4), angle_degrees=45),
    ]
    generator = random.Random(30)
    row_top = 64
    for group_label, items, color in LOADOUT_GROUPS:
        label_markup, label_width = plain_lettering(group_label, "marker", 22, 40, row_top + 40, color)
        body.append(f'<g transform="rotate(-4 44 {row_top + 40})">{label_markup}</g>')
        cursor = 266
        for item in items:
            item_size = 23
            item_width = measure_text(item, "display", item_size, 0.03) + 28
            if cursor + item_width > width - 30:
                cursor = 330
                row_top += 70
            jitter = generator.uniform(-5, 5)
            top, bottom = row_top + 10 + jitter, row_top + 56 + jitter
            skew = generator.choice([0, 6, -6])
            shape = [(cursor + max(skew, 0), top), (cursor + item_width + max(skew, 0), top),
                     (cursor + item_width - max(-skew, 0), bottom), (cursor - max(-skew, 0), bottom)]
            text_color = INK
            label = plain_lettering(item, "display", item_size, cursor + item_width / 2, bottom - 13, text_color,
                                    anchor="middle", tracking_em=0.03)[0]
            body.append(die_cut_sticker(shape, color, label, rotation=generator.uniform(-6, 6),
                                        pivot=(cursor + item_width / 2, (top + bottom) / 2), border_width=7, shadow_offset=(4, 5)))
            cursor += item_width + generator.uniform(13, 20)
        row_top += 86
    tape = [(1080, height - 90), (1230, height - 108), (1236, height - 70), (1086, height - 52)]
    body.append(f'<polygon points="{points_attribute(tape)}" fill="{YELLOW}" opacity="0.9" stroke="{INK}" stroke-width="2"/>')
    body.append(f'<g transform="rotate(-7 1158 {height - 74})">{plain_lettering("MADE ON A MAC", "mono_bold", 15, 1158, height - 68, INK, anchor="middle", tracking_em=0.08)[0]}</g>')
    # The whole lid tears now and then, no single sticker blinks on its own
    body = [glitched("lid", "".join(body), (10, 10, width - 20, height - 20), delay_seconds=2.2, period_seconds=9.0,
                     shift_pixels=34, slice_count=5, seed=27, host_dropout=False)]
    body.append(f'<rect width="{width}" height="{height}" filter="url(#grain)" opacity="0.4"/>')
    write_asset("loadout.svg", svg_document(width, height, "".join(body), title="Loadout",
                                            description="Sticker-bombed laptop lid with the stack: Apple platforms, on-device AI, audio and graphics, low-level and more"))


def build_footer():
    width, height = CANVAS_WIDTH, 340
    generator = random.Random(12)
    torn_edge = [(0, 40)]
    x = 0
    while x < width:
        x += generator.uniform(14, 34)
        torn_edge.append((min(x, width), 40 + generator.uniform(-14, 14)))
    outline = torn_edge + [(width, height), (0, height)]
    body = [
        f'<polygon points="{points_attribute(outline)}" fill="{INK}"/>',
        halftone_field(0, 30, width, height - 30, 14, VIOLET, lambda u, v: 5.2 * max(0.0, u - 0.45) * v, angle_degrees=30),
        f'<polyline points="{points_attribute(torn_edge)}" fill="none" stroke="{PAPER}" stroke-width="4" stroke-linejoin="round"/>',
    ]
    title_markup, title_shape, title_width = misprinted_lettering("TO BE CONTINUED", "display", 96, 60, 178, fill=YELLOW,
                                                        outline=INK, outline_width=8, plates=((MAGENTA, -8, -5), (CYAN, 7, 6)))
    dots_markup, _ = plain_lettering("...", "display", 96, 60 + title_width + 6, 178, YELLOW, extra=f'stroke="{INK}" stroke-width="3"')
    body.append(f'<g transform="rotate(-3 60 178)">'
                + glitched("continued", title_markup + dots_markup, (50, 96, title_width + 120, 100), delay_seconds=1.8,
                           period_seconds=6.0, shape_path_data=title_shape, shift_pixels=26, slice_count=5, seed=19)
                + "</g>")
    # Next issue: the circuit simulator, its name still blacked out
    next_issue_label, _ = plain_lettering("next issue:", "marker", 26, 800, 96, YELLOW)
    redaction_width = 330
    redaction = (
        f'<rect x="804" y="110" width="{redaction_width}" height="46" fill="{INK}" transform="translate(5 6)"/>'
        f'<rect x="800" y="110" width="{redaction_width}" height="46" fill="{INK}" stroke="{PAPER}" stroke-width="3"/>'
        + plain_lettering("CODENAME [REDACTED]", "mono_bold", 15, 800 + redaction_width / 2, 139, YELLOW,
                          anchor="middle", tracking_em=0.14)[0]
        + f'<polygon points="1088,102 1150,108 1146,126 1084,120" fill="{MAGENTA}" opacity="0.92" stroke="{INK}" stroke-width="2"/>'
    )
    spec_lines = ["a native circuit simulator for macOS",
                  "74LS at the pin, GAL22V10 from .jed,",
                  "27C256 from HEX, 555 timers, 7-seg",
                  "block view + chip view, one simulator"]
    body.append(f'<g transform="rotate(-3 800 130)">{next_issue_label}{redaction}'
                + text_block(spec_lines, "mono_bold", 15, 802, 186, 21, PAPER, 0.88) + "</g>")
    contact = "> ping adron30  ·  links below"
    contact_width = measure_text(contact, "mono_bold", 19, 0.02)
    body.append(f'<rect x="56" y="244" width="{contact_width + 34:.0f}" height="42" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    body.append(plain_lettering(contact, "mono_bold", 19, 73, 272, INK, tracking_em=0.02)[0])
    body.append(spray_splatter(1226, 90, 26, MAGENTA, seed=41, drip_count=3, drip_length=26))
    body.append(marker_doodle("x", 1226, 90, 12, INK, stroke_width=6))
    tape_text = "SIGNAL LOST // SIGNAL FOUND"
    tape_text_width = measure_text(tape_text, "mono_bold", 14, 0.04)
    tape_label = (f'<rect x="240" y="5" width="{tape_text_width + 26:.0f}" height="26" fill="{INK}"/>'
                  + plain_lettering(tape_text, "mono_bold", 14, 253, 23, YELLOW, tracking_em=0.04)[0])
    body.append(hazard_tape(540, 300, 780, 32, -3, tape_label, key="footer-tape"))
    body.append(marker_doodle("crown", 66, 92, 26, YELLOW, rotation=-12, stroke_width=4.5))
    body.append(edge_label("END OF ISSUE #01", 60, height - 18))
    body.append(f'<rect width="{width}" height="{height}" filter="url(#grain)" opacity="0.4"/>')
    write_asset("footer.svg", svg_document(width, height, "".join(body), title="To be continued",
                                           description="Torn comic-page footer: to be continued, next issue: a native circuit simulator for macOS, codename redacted, contact links below"))


if __name__ == "__main__":
    ASSET_DIRECTORY.mkdir(exist_ok=True)
    build_hero()
    for section in SECTIONS:
        build_section_header(*section)
    build_bench_page()
    build_loadout()
    build_footer()
