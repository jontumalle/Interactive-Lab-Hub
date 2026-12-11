#!/usr/bin/env python3
"""Generate millimetre-scale laser SVGs with outlined engraving."""

import argparse
from pathlib import Path
from xml.etree import ElementTree as ET

import cairo


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 175, 152
SOURCE_X, PORT_X = 52, 111
ROW_Y = (41, 64, 87, 110)
SOURCES = ("VOICE", "BEACON", "SENSOR", "DISTRESS")
PORTS = (
    ("LONG", 3, "ENCRYPTED"),
    ("SHORT", 1, "UNENCRYPTED"),
    ("LONG", 2, "UNENCRYPTED"),
    ("SHORT", 2, "ENCRYPTED"),
)
TRANSMIT = (87.5, 130)
MOUNT_DIAMETER = 3.4
BUTTON_MOUNT_DIAMETER = 3.3
JACK_OPTIONS = (6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10, 10.5, 11, 12)
CUT = {"fill": "none", "stroke": "#ff0000", "stroke-width": "0.01"}
ENGRAVE = {"fill": "#000000", "stroke": "none"}


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


def svg(width, height, title):
    document = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": f"{width}mm",
        "height": f"{height}mm",
        "viewBox": f"0 0 {width} {height}",
    })
    ET.SubElement(document, "title").text = title
    return document


def circle(group, name, x, y, diameter):
    ET.SubElement(group, "circle", {
        "id": name, "cx": number(x), "cy": number(y), "r": number(diameter / 2),
        **CUT,
    })


def rectangle(group, name, x, y, width, height, style, corner_radius=0):
    ET.SubElement(group, "rect", {
        "id": name, "x": number(x), "y": number(y), "width": number(width),
        "height": number(height), "rx": number(corner_radius), **style,
    })


class Engraving:
    def __init__(self, group):
        self.group = group
        self.context = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))
        options = cairo.FontOptions()
        options.set_hint_style(cairo.HINT_STYLE_NONE)
        options.set_hint_metrics(cairo.HINT_METRICS_OFF)
        self.context.set_font_options(options)

    def label(self, name, text, x, center_y, font_size, *, centered=False, bold=False):
        weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
        self.context.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, weight)
        self.context.set_font_size(font_size)
        bounds = self.context.text_extents(text)
        left = x - bounds.width / 2 if centered else x
        self.context.new_path()
        self.context.move_to(left - bounds.x_bearing,
                             center_y - bounds.y_bearing - bounds.height / 2)
        self.context.text_path(text)
        commands = {cairo.PATH_MOVE_TO: "M", cairo.PATH_LINE_TO: "L",
                    cairo.PATH_CURVE_TO: "C", cairo.PATH_CLOSE_PATH: "Z"}
        segments = [" ".join([commands[verb], *(number(value) for value in coords)])
                    for verb, coords in self.context.copy_path()]
        # Cairo ends closed outlines with a move to the previous contour start.
        if segments[-1].startswith("M "):
            segments.pop()
        ET.SubElement(self.group, "path", {"id": name, "aria-label": text,
                                             "d": " ".join(segments), **ENGRAVE})


def button_pattern(group, x, y, diameter):
    # SparkFun BOB-16842 Eagle board, top view, relative to the switch center.
    circle(group, "transmit-opening", x, y, diameter)
    circle(group, "transmit-mount-left", x - 10.16, y - 5.08, BUTTON_MOUNT_DIAMETER)
    circle(group, "transmit-mount-right", x + 10.16, y - 5.08, BUTTON_MOUNT_DIAMETER)


def faceplate(jack_diameter, button_diameter):
    document = svg(WIDTH, HEIGHT, "The Last Transmission patch panel")
    engraving = ET.SubElement(document, "g", {"id": "ENGRAVE"})
    cuts = ET.SubElement(document, "g", {"id": "CUT"})
    labels = Engraving(engraving)

    labels.label("title", "TRANSMITTER", 87.5, 12.5, 7.4, centered=True, bold=True)
    rectangle(engraving, "header-rule", 13, 22, 149, 0.35, ENGRAVE)
    labels.label("sources-heading", "SOURCES", 13, 29.5, 3.9, bold=True)
    labels.label("ports-heading", "PORT REGISTER", 127, 29.5, 3.9, bold=True)
    labels.label("transmit-label", "TRANSMIT", 100, 130, 4.2, bold=True)

    for index, (source, port, y) in enumerate(zip(SOURCES, PORTS, ROW_Y), start=1):
        source_id = source.lower()
        range_name, delay, encryption = port
        labels.label(f"{source_id}-label", source, 13, y, 4.8, bold=True)
        labels.label(f"port-{index}-number", str(index), 127, y, 5.9, centered=True, bold=True)
        labels.label(f"port-{index}-range-delay", f"{range_name} / DELAY {delay}", 135, y - 2.8, 3.55)
        labels.label(f"port-{index}-encryption", encryption, 135, y + 2.8, 3.55)
        circle(cuts, f"{source_id}-jack", SOURCE_X, y, jack_diameter)
        circle(cuts, f"port-{index}-jack", PORT_X, y, jack_diameter)

    button_pattern(cuts, *TRANSMIT, button_diameter)
    for side, x in (("left", 8), ("right", WIDTH - 8)):
        for mount, y in (("top", 8), ("mid", HEIGHT / 2), ("bottom", HEIGHT - 8)):
            circle(cuts, f"mount-{side}-{mount}", x, y, MOUNT_DIAMETER)
    rectangle(cuts, "panel-outline", 0, 0, WIDTH, HEIGHT, CUT, corner_radius=4)
    return document


def fit_coupon(button_diameter):
    width, height = 145, 50
    document = svg(width, height, "Patch panel jack and Transmit fit coupon")
    engraving = ET.SubElement(document, "g", {"id": "ENGRAVE"})
    cuts = ET.SubElement(document, "g", {"id": "CUT"})
    labels = Engraving(engraving)

    for index, diameter in enumerate(JACK_OPTIONS):
        row, column = divmod(index, 6)
        x, y = 10 + 17 * column, 16 + 24 * row
        labels.label(f"jack-size-label-{index}", number(diameter), x, y - 10, 3.7,
                     centered=True, bold=True)
        circle(cuts, f"jack-test-{index}", x, y, diameter)
    labels.label("transmit-test-label", "TRANSMIT", 124, 7, 3.5, centered=True, bold=True)
    button_pattern(cuts, 124, 23, button_diameter)
    rectangle(cuts, "coupon-outline", 0, 0, width, height, CUT, corner_radius=3)
    return document


def write_svg(document, path):
    ET.indent(document)
    ET.ElementTree(document).write(path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jack-dia", type=float, default=8, help="Jack barrel opening in mm")
    parser.add_argument("--button-dia", type=float, default=12.5, help="Transmit opening in mm")
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args()
    if not 5 <= args.jack_dia <= 13 or not 8 <= args.button_dia <= 15:
        parser.error("Use a jack diameter of 5–13 mm and a button opening of 8–15 mm")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_svg(faceplate(args.jack_dia, args.button_dia), args.output_dir / "patch-panel.svg")
    write_svg(fit_coupon(args.button_dia), args.output_dir / "patch-panel-fit-coupon.svg")


if __name__ == "__main__":
    main()
