"""Generate the two millimetre-scale receiver laser files."""

from pathlib import Path


PANEL_WIDTH = 150
PANEL_HEIGHT = 105
CORNER_RADIUS = 3
CORNER_INSET = 7
PANEL_SCREW_DIAMETER = 3.4

# Origins are the front-view top-left corners of the two PCBs.
PI_ORIGIN = (61, 27)
PI_HOLE_OFFSETS = ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5))
PI_SCREW_DIAMETER = 2.9

STICK_ORIGIN = (18.3, 40.3)
STICK_CENTER_OFFSET = (12.7, 12.7)
STICK_OPENING_DIAMETER = 30
STICK_HOLE_COLUMNS = (2.54, 22.86)
STICK_HOLE_ROWS = (2.54, 22.86, 48.26)
STICK_SCREW_DIAMETER = 3.4

# The PiTFT opening is relative to the Pi PCB. It includes both screen buttons.
PITFT_OPENING = (-3, -4, 44, 33)


def hole(x, y, diameter):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{diameter / 2:g}"/>'


def rounded_rect(x, y, width, height, radius):
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{width:g}" '
        f'height="{height:g}" rx="{radius:g}" ry="{radius:g}"/>'
    )


def write_part(filename, title, inner_cuts):
    corners = [
        hole(x, y, PANEL_SCREW_DIAMETER)
        for x in (CORNER_INSET, PANEL_WIDTH - CORNER_INSET)
        for y in (CORNER_INSET, PANEL_HEIGHT - CORNER_INSET)
    ]
    outline = rounded_rect(0, 0, PANEL_WIDTH, PANEL_HEIGHT, CORNER_RADIUS)
    cuts = "\n".join(f"    {shape}" for shape in (*inner_cuts, *corners, outline))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PANEL_WIDTH}mm" '
        f'height="{PANEL_HEIGHT}mm" viewBox="0 0 {PANEL_WIDTH} {PANEL_HEIGHT}">\n'
        f"  <title>{title}</title>\n"
        '  <g id="cut" fill="none" stroke="#ff0000" stroke-width="0.025">\n'
        f"{cuts}\n"
        "  </g>\n"
        "</svg>\n"
    )
    Path(__file__).with_name(filename).write_text(svg, encoding="utf-8")


def main():
    pi_x, pi_y = PI_ORIGIN
    stick_x, stick_y = STICK_ORIGIN
    opening_x, opening_y, opening_width, opening_height = PITFT_OPENING
    stick_offset_x, stick_offset_y = STICK_CENTER_OFFSET
    face = [
        rounded_rect(pi_x + opening_x, pi_y + opening_y, opening_width, opening_height, 2),
        hole(stick_x + stick_offset_x, stick_y + stick_offset_y, STICK_OPENING_DIAMETER),
        *[rounded_rect(101, y, 27, 3, 1.5) for y in (60, 66, 72, 78)],
    ]
    carrier = [
        *[hole(pi_x + x, pi_y + y, PI_SCREW_DIAMETER) for x, y in PI_HOLE_OFFSETS],
        *[
            hole(stick_x + x, stick_y + y, STICK_SCREW_DIAMETER)
            for x in STICK_HOLE_COLUMNS
            for y in STICK_HOLE_ROWS
        ],
        *[rounded_rect(51, y, 2.5, 6, 1.25) for y in (59, 69)],
    ]
    write_part("receiver-faceplate.svg", "Receiver faceplate", face)
    write_part("receiver-carrier.svg", "Receiver hardware carrier", carrier)


if __name__ == "__main__":
    main()
