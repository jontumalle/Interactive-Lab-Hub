"""Generate laser-cut shell panels and a placement drawing in millimetres."""

import argparse
from pathlib import Path


INSIDE_WIDTH = 550
INSIDE_DEPTH = 240


def dimensions(value):
    """Keep integers readable and avoid floating-point tails in SVG dimensions."""
    return f"{value:g}"


def svg(width, height, body):
    width, height = (dimensions(value) for value in (width, height))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" '
        f'height="{height}mm" viewBox="0 0 {width} {height}">\n'
        f'{body}\n</svg>\n'
    )


def write_panel(directory, filename, width, height, quantity, name):
    width, height = (dimensions(value) for value in (width, height))
    body = (
        f'  <title>{name} ({quantity} required)</title>\n'
        f'  <rect width="{width}" height="{height}" fill="none" '
        'stroke="#ff0000" stroke-width="0.1"/>'
    )
    (directory / filename).write_text(svg(float(width), float(height), body))


def write_layout(directory):
    body = """  <title>Last Transmission case, inside views</title>
  <desc>Placement drawing only. The lid and base are each 550 by 240 millimetres inside.</desc>
  <style>
    text { fill: #182832; font: 8px sans-serif; }
    .title { font-size: 10px; font-weight: bold; }
    .shell { fill: #fff; stroke: #182832; stroke-width: 0.75; }
    .module { fill: #e5eff4; stroke: #33566b; stroke-width: 0.65; }
    .cable { fill: none; stroke: #146868; stroke-width: 1.1; stroke-dasharray: 3 2; }
    .fit { fill: none; stroke: #33566b; stroke-dasharray: 3 2; stroke-width: 0.65; }
  </style>
  <text class="title" x="15" y="18">Lid interior · player side</text>
  <text x="565" y="18" text-anchor="end">Placement guide only · dimensions in mm</text>
  <rect class="shell" x="15" y="27" width="550" height="240"/>
  <rect class="fit" x="29" y="91" width="191" height="150"/>
  <text x="124.5" y="149" text-anchor="middle">7-inch Hosyond HDMI screen</text>
  <text x="124.5" y="163" text-anchor="middle">Start low over the receiver</text>
  <rect class="fit" x="319" y="58" width="213" height="153"/>
  <text x="425.5" y="130" text-anchor="middle">Printed attribute legend</text>
  <text x="425.5" y="144" text-anchor="middle">Clip to lid</text>
  <path class="cable" d="M 220,121 H 238 Q 257,121 257,140 V 265"/>
  <path class="cable" d="M 220,133 H 234 Q 247,133 247,148 V 258"/>
  <text x="266" y="126">HDMI and USB</text>
  <text x="266" y="137">Leave plug clearance</text>
  <text x="268" y="255">Hinge bend</text>
  <text class="title" x="15" y="295">Base interior · viewed from above</text>
  <text x="565" y="295" text-anchor="end">550 × 240 mm inside</text>
  <rect class="shell" x="15" y="304" width="550" height="240"/>
  <text x="290" y="319" text-anchor="middle">Rear · hinge edge</text>
  <rect class="module" x="28" y="329" width="150" height="105"/>
  <text x="103" y="370" text-anchor="middle">Receiver</text>
  <text x="103" y="383" text-anchor="middle">150 × 105</text>
  <text x="103" y="396" text-anchor="middle">Pi, joystick and navigation buttons</text>
  <path class="cable" d="M 131,434 V 444 Q 131,449 142,449 H 175 Q 185,449 185,438 V 331 Q 185,318 201,318 H 245 Q 257,318 257,306"/>
  <text x="40" y="446">Clear the HDMI adapter</text>
  <text x="15" y="281">Dashed line shows a trial cable route. Fit with the lid open and closed.</text>
  <rect class="module" x="193" y="329" width="160" height="160"/>
  <text x="273" y="404" text-anchor="middle">Decoder</text>
  <text x="273" y="417" text-anchor="middle">160 × 160</text>
  <rect class="module" x="368" y="329" width="175" height="152"/>
  <text x="455.5" y="400" text-anchor="middle">Patch panel</text>
  <text x="455.5" y="413" text-anchor="middle">175 × 152</text>
  <rect class="fit" x="40" y="455" width="124" height="75"/>
  <text x="102" y="487" text-anchor="middle">Speaker fit zone</text>
  <text x="102" y="501" text-anchor="middle">Aim grille toward player</text>
  <rect class="fit" x="458" y="498" width="83" height="32"/>
  <text x="499.5" y="518" text-anchor="middle">Remote mic if needed</text>
  <text x="290" y="532" text-anchor="middle">Front · player edge</text>"""
    (directory / "06-placement-guide.svg").write_text(svg(580, 560, body))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=float, default=6, help="Measured plywood thickness")
    parser.add_argument("--base-height", type=float, default=112, help="Base wall height")
    parser.add_argument("--lid-height", type=float, default=44, help="Lid wall height")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    if min(args.stock, args.base_height, args.lid_height) <= 0:
        parser.error("Stock and wall heights must be positive")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    outside_width = INSIDE_WIDTH + 2 * args.stock
    outside_depth = INSIDE_DEPTH + 2 * args.stock
    panels = [
        ("01-floor-and-lid-skins.svg", outside_width, outside_depth, 2, "Floor and lid skins"),
        ("02-base-long-walls.svg", outside_width, args.base_height, 2, "Base front and rear walls"),
        ("03-base-end-walls.svg", INSIDE_DEPTH, args.base_height, 2, "Base left and right walls"),
        ("04-lid-long-walls.svg", outside_width, args.lid_height, 2, "Lid front and rear walls"),
        ("05-lid-end-walls.svg", INSIDE_DEPTH, args.lid_height, 2, "Lid left and right walls"),
    ]
    for filename, width, height, quantity, name in panels:
        write_panel(args.output_dir, filename, width, height, quantity, name)
    write_layout(args.output_dir)


if __name__ == "__main__":
    main()
