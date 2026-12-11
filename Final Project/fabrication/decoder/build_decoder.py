#!/usr/bin/env python3
"""Generate the decoder laser SVGs and print-ready STL files in millimeters."""

import argparse
from math import acos, cos, pi, sin
from pathlib import Path
from xml.etree import ElementTree as ET

import cairo
import numpy as np
from manifold3d import CrossSection, Manifold, OpType
from trimesh import Trimesh


ROOT = Path(__file__).resolve().parent
SYMBOLS = ("triangle", "moon", "star", "square", "sun", "wave", "cross", "hexagon")
CUT = {"fill": "none", "stroke": "#ff0000", "stroke-width": "0.01"}
ENGRAVE = {"fill": "#000000", "stroke": "none"}
DISK_DIAMETER, RING_OPENING, RING_DIAMETER = 100, 105, 150
HUB_BOLT_OFFSET = 10.5
RING_BOLT_RADIUS = 66
PANEL_HALF_SIZE, CASE_BOLT_OFFSET = 80, 71
TRAY_BOLT_OFFSET, PCB_BOLT_OFFSET = 32, 10.16
HUB_HEIGHT = 8.6
FIT_STEPS = (0.05, 0.15, 0.25)


def radial(radius, turn):
    angle = turn * 2 * pi
    return radius * sin(angle), -radius * cos(angle)


def mm(value):
    return f"{value:.3f}".rstrip("0").rstrip(".")


def svg(width, height, title):
    document = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": f"{width}mm", "height": f"{height}mm",
        "viewBox": f"0 0 {width} {height}",
    })
    ET.SubElement(document, "title").text = title
    return document


def circle(group, name, x, y, diameter):
    ET.SubElement(group, "circle", {
        "id": name, "cx": mm(x), "cy": mm(y), "r": mm(diameter / 2), **CUT,
    })


def rect(group, name, x, y, width, height, corner):
    ET.SubElement(group, "rect", {
        "id": name, "x": mm(x), "y": mm(y), "width": mm(width),
        "height": mm(height), "rx": mm(corner), **CUT,
    })


def write_svg(document, path):
    ET.indent(document)
    ET.ElementTree(document).write(path, encoding="utf-8", xml_declaration=True)


def engraving_label(group, name, content, x, y, size):
    context = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))
    options = cairo.FontOptions()
    options.set_hint_style(cairo.HINT_STYLE_NONE)
    options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    context.set_font_options(options)
    context.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    context.set_font_size(size)
    bounds = context.text_extents(content)
    context.move_to(x - bounds.width / 2 - bounds.x_bearing,
                    y - bounds.height / 2 - bounds.y_bearing)
    context.text_path(content)
    commands = {cairo.PATH_MOVE_TO: "M", cairo.PATH_LINE_TO: "L",
                cairo.PATH_CURVE_TO: "C", cairo.PATH_CLOSE_PATH: "Z"}
    segments = [" ".join((commands[verb], *(mm(value) for value in coords)))
                for verb, coords in context.copy_path()]
    if segments[-1].startswith("M "):
        segments.pop()
    ET.SubElement(group, "path", {"id": name, "d": " ".join(segments), **ENGRAVE})


def ink(group, name, x, y, shape):
    contours = []
    for contour in shape.translate((x, y)).to_polygons():
        points = [f"{mm(px)} {mm(py)}" for px, py in contour]
        contours.append("M " + " L ".join(points) + " Z")
    ET.SubElement(group, "path", {
        "id": name, "d": " ".join(contours), "fill-rule": "evenodd", **ENGRAVE,
    })


def stroke(points, width=0.95, closed=False):
    cap = CrossSection.circle(width / 2, 16)
    ends = points[1:] + (points[:1] if closed else [])
    segments = [CrossSection.batch_hull([cap.translate(a), cap.translate(b)])
                for a, b in zip(points, ends)]
    return CrossSection.batch_boolean(segments, OpType.Add)


def stamps():
    triangle = stroke([radial(4.9, i / 3) for i in range(3)], closed=True)
    moon = (CrossSection.circle(4.85, 80)
            - CrossSection.circle(4.45, 80).translate((2.45, -1.3))).translate((0.55, 0))
    star = stroke([radial(4.95 if i % 2 == 0 else 2.15, i / 10) for i in range(10)],
                  closed=True)
    square = stroke([(-3.7, -3.7), (3.7, -3.7), (3.7, 3.7), (-3.7, 3.7)], closed=True)
    rays = [stroke([radial(3.5, i / 8), radial(5.05, i / 8)], 0.75) for i in range(8)]
    sun = (CrossSection.circle(2.65, 64) - CrossSection.circle(1.7, 64))
    sun = CrossSection.batch_boolean([sun, *rays], OpType.Add)
    wave = CrossSection.batch_boolean([
        stroke([(i * 0.4 - 4.8, y + 0.55 * sin(i * pi / 8)) for i in range(25)], 0.8)
        for y in (-2.45, 0, 2.45)
    ], OpType.Add)
    cross = stroke([(-3.9, 0), (3.9, 0)], 1.25) + stroke([(0, -3.9), (0, 3.9)], 1.25)
    hexagon = stroke([radial(4.9, i / 6 + 1 / 12) for i in range(6)], closed=True)
    return (triangle, moon, star, square, sun, wave, cross, hexagon)


def faceplate():
    document = svg(160, 160, "Decoder rotating symbol disk and fixed number ring")
    engrave = ET.SubElement(document, "g", {"id": "ENGRAVE"})
    cut = ET.SubElement(document, "g", {"id": "CUT"})
    center = 80

    for i, (name, shape) in enumerate(zip(SYMBOLS, stamps())):
        turn = i / 8
        dx, dy = radial(39.5, turn)
        ink(engrave, name, center + dx, center + dy, shape)
        ink(engrave, f"disk-index-{i + 1}", center, center,
            stroke([radial(46.2, turn), radial(48, turn)], 0.85))
        ink(engrave, f"ring-index-{i + 1}", center, center,
            stroke([radial(54.4, turn), radial(57, turn)], 0.85))
        dx, dy = radial(63.5, turn)
        engraving_label(engrave, f"position-{i + 1}", str(i + 1), center + dx, center + dy, 9.7)

    engraving_label(engrave, "home", "HOME", center, center - 71, 3.9)
    engraving_label(engrave, "press", "PRESS", center, center, 4.15)
    for i, x in enumerate((center - HUB_BOLT_OFFSET, center + HUB_BOLT_OFFSET), 1):
        circle(cut, f"hub-bolt-{i}", x, center, 3.3)
    for i in range(4):
        dx, dy = radial(RING_BOLT_RADIUS, i / 4 + 1 / 16)
        circle(cut, f"ring-bolt-{i + 1}", center + dx, center + dy, 3.4)
    circle(cut, "symbol-disk", center, center, DISK_DIAMETER)
    circle(cut, "ring-opening", center, center, RING_OPENING)
    circle(cut, "number-ring", center, center, RING_DIAMETER)
    return document


def support():
    document = svg(170, 215, "Decoder backer and encoder support tray")
    ET.SubElement(document, "desc").text = (
        "Two parts cut from 6 mm stock. Mount the encoder on the small tray. "
        "Hang the tray below the square backer on the two matching M3 holes."
    )
    cut = ET.SubElement(document, "g", {"id": "CUT"})
    backer = ET.SubElement(cut, "g", {"id": "backer"})
    tray = ET.SubElement(cut, "g", {"id": "encoder-tray"})
    x, y, tray_y = 85, 85, 190
    circle(backer, "hub-clearance", x, y, 37)
    for i in range(4):
        dx, dy = radial(RING_BOLT_RADIUS, i / 4 + 1 / 16)
        circle(backer, f"ring-bolt-{i + 1}", x + dx, y + dy, 3.4)
    for i, dx in enumerate((-TRAY_BOLT_OFFSET, TRAY_BOLT_OFFSET), 1):
        circle(backer, f"backer-tray-bolt-{i}", x + dx, y, 3.4)
        circle(tray, f"tray-bolt-{i}", x + dx, tray_y, 3.4)
    for side, sign_x in (("left", -1), ("right", 1)):
        for edge, sign_y in (("upper", -1), ("lower", 1)):
            circle(backer, f"case-{edge}-{side}", x + sign_x * CASE_BOLT_OFFSET,
                   y + sign_y * CASE_BOLT_OFFSET, 3.4)
            circle(tray, f"pcb-{edge}-{side}", x + sign_x * PCB_BOLT_OFFSET,
                   tray_y + sign_y * PCB_BOLT_OFFSET, 2.7)
    rect(backer, "backer-outline", x - PANEL_HALF_SIZE, y - PANEL_HALF_SIZE,
         2 * PANEL_HALF_SIZE, 2 * PANEL_HALF_SIZE, 5)
    rect(tray, "tray-outline", x - 38, tray_y - 19, 76, 38, 3)
    return document


def d_socket(diameter, across_flat, depth):
    radius = diameter / 2
    # across_flat is measured from the shaft's flat to its opposite round side.
    angle = acos((across_flat - radius) / radius)
    outline = [(radius * cos(t), radius * sin(t))
               for t in np.linspace(angle, 2 * pi - angle, 97)]
    profile = CrossSection([outline])
    bottom = HUB_HEIGHT - depth
    bore = profile.extrude(depth + 0.1).translate((0, 0, bottom))
    inlet = profile.extrude(0.5, scale_top=(1.10, 1.10)).translate((0, 0, HUB_HEIGHT - 0.4))
    return bore + inlet


def cylinder(radius, height, z=0):
    return Manifold.cylinder(height, radius, circular_segments=96).translate((0, 0, z))


def hub(socket):
    flange = cylinder(16, 4)
    boss = cylinder(6.15, HUB_HEIGHT - 3.9, 3.9)
    bolts = [cylinder(1.7, 4.2, -0.1).translate((x, 0, 0))
             for x in (-HUB_BOLT_OFFSET, HUB_BOLT_OFFSET)]
    return Manifold.batch_boolean([flange + boss, socket, *bolts], OpType.Subtract)


def coupon(diameter, across_flat, depth):
    plugs = []
    for i, allowance in enumerate(FIT_STEPS, 1):
        plug = cylinder(6.8, HUB_HEIGHT)
        socket = d_socket(diameter + allowance, across_flat + allowance, depth)
        divots = [cylinder(0.5, 0.65, HUB_HEIGHT - 0.55)
                  .translate(((j - (i - 1) / 2) * 1.5, -4.9, 0)) for j in range(i)]
        plug = Manifold.batch_boolean([plug, socket, *divots], OpType.Subtract)
        plugs.append(plug.translate((10 + (i - 1) * 18, 10, 0)))
    return Manifold.batch_boolean(plugs, OpType.Add)


def export_mesh(solid, target, components):
    geometry = solid.to_mesh()
    mesh = Trimesh(vertices=geometry.vert_properties[:, :3], faces=geometry.tri_verts)
    if (not mesh.is_watertight or not mesh.is_winding_consistent or mesh.volume <= 0
            or len(solid.decompose()) != components):
        raise ValueError(f"Invalid mesh for {target.name}")
    mesh.export(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shaft-diameter", type=float, default=6)
    parser.add_argument("--shaft-across-flat", type=float, default=4.5)
    parser.add_argument("--socket-depth", type=float, default=6)
    parser.add_argument("--fit-allowance", type=float, default=0.15)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args()
    diameter, across_flat, depth, allowance = (
        args.shaft_diameter, args.shaft_across_flat, args.socket_depth, args.fit_allowance
    )
    if not (0 < diameter <= 8 and diameter / 2 < across_flat < diameter
            and 1 <= depth <= HUB_HEIGHT - 2 and 0 <= allowance <= 0.5):
        parser.error("Use a D shaft up to 8 mm, a 1–6.6 mm pocket and a 0–0.5 mm allowance.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_svg(faceplate(), args.output_dir / "decoder-face.svg")
    write_svg(support(), args.output_dir / "decoder-support.svg")
    socket = d_socket(diameter + allowance, across_flat + allowance, depth)
    export_mesh(hub(socket), args.output_dir / "decoder-hub.stl", 1)
    export_mesh(coupon(diameter, across_flat, depth), args.output_dir / "decoder-shaft-fit.stl", 3)


if __name__ == "__main__":
    main()
