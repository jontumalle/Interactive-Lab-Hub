# Puzzle 3 patch panel

Import [patch-panel-12mm.svg](patch-panel-12mm.svg) into the laser software at 100%. The outline is **175 × 152 mm**, with eight **Ø12 mm** openings for the stepped jacks. The layout assumes the **Ø11.7 mm** body passes through the plywood and the **Ø14 mm** flange seats on the front.

Set **black** to filled engraving and **red** to through-cut. Engrave first, cut the internal openings, then cut the perimeter. All labels are vector outlines.

For alternate hardware, use [patch-panel-fit-coupon.svg](patch-panel-fit-coupon.svg) in the same stock. It has 12 labeled jack openings and the green Transmit button pattern. The [original Ø8 mm faceplate](patch-panel.svg) is also available.

To change the round jack openings, run the generator with Python 3, Pycairo, and DejaVu Sans installed. On Raspberry Pi OS the package names are `python3-cairo` and `fonts-dejavu-core`. For example, to cut at Ø7.5 mm, run this command from this directory.

```sh
python3 make_panel.py --jack-dia 7.5 --output-dir /tmp/last-transmission-patch-panel
```

## Mounting

- Use 5–6 mm laser-compatible plywood if the jack nuts fully engage at that thickness. If the threads need thinner stock, use 3 mm plywood and add a rigid brace under the clear center span between the jack columns. Bolt or screw the brace into the case structure and end it before the Transmit PCB area. Patch insertion and removal should load the faceplate and case supports.
- Support the plate along both outer sides with rigid rails or six posts. Use M3 screws through the six Ø3.4 mm holes. Their centers are `x = 8, 167` at `y = 8, 76, 144`, measured from the top-left of the faceplate. Leave depth behind the faceplate for jack terminals, washers, cable bends, and the Qwiic plug. Tie the cable harness to the case so it can be disconnected for service.
- Install the eight insulated banana jacks with their supplied hardware. The source centers are at `x = 52`, the port centers at `x = 111`, each at `y = 41, 64, 87, 110`. Check that the installed plug bodies and leads leave the engraved labels visible.
- Bolt the green SparkFun Qwiic Button behind the faceplate using its two PCB holes. Run M3 or 4-40 screws from the player side through the panel, equal-height nylon spacers, and PCB. Secure with washers and matching locknuts. Orient the PCB so its mounting holes are above the actuator as viewed from the front. The aperture is Ø12.5 mm at `(87.5, 130)` and the two Ø3.3 mm screw centers are `(77.34, 124.92)` and `(97.66, 124.92)`. Use the coupon to select spacers that leave the cap slightly proud and let it click and release freely. You can adjust the aperture with `--button-dia` if needed. [SparkFun board drawing](https://cdn.sparkfun.com/assets/learn_tutorials/1/1/0/8/SparkFun_Qwiic_Button_Board_Dimensions.png) · [SparkFun Eagle source](https://github.com/sparkfun/Qwiic_Button/blob/master/Hardware/Qwiic_Button.brd)

## Temporary tabletop riser

Cut both files at 100% from **3 mm laser-grade plywood**. All red paths are through-cuts. In the rails file, cut the round holes and rectangular slots before the part outlines.

| Cut file | Pieces |
| --- | --- |
| [Side walls](transmitter-riser-walls.svg) | Two identical 152 × 127 mm walls, one for each side |
| [Top rails and feet](transmitter-riser-rails-and-feet.svg) | Two 152 × 24 mm mounting rails and four 80 × 55 mm cross feet |

1. Cross-slot two feet onto the bottom of each wall so the feet sit flat on the bench. Slide a top rail over the two tabs on each wall.
2. Place one assembly under each side of the panel. Orient both rails with the screw holes toward the outside edges and the walls toward the middle. Fasten the panel to the rails through its existing holes with **M3 × 12 mm screws, washers, and nuts**.
3. Check that the jack terminals, Transmit PCB, and cables clear the bench. The underside of the panel sits nominally **5 in (127 mm) above the bench**, and the assembled footprint is **223 × 152 mm**. The slots are drawn at 3.0 mm. If your stock fits loosely, shim the joints with tape. Steady the panel when pulling tight plugs.

If you already cut the rails for the 50 mm version, reuse them and cut the taller walls and four updated feet.

## Connection order

Use the [Perma-Proto solder guide](solder-guide.md) for the physical Pi header pins, harness routing past the decoder wheel, and meter checks.

Wire each banana jack through the existing 1 kΩ series resistor to the matching Pi BCM pin. Connect the Transmit board to the Qwiic chain. The engraving includes the port register from the game design. [Game hardware guide](../../end-to-end/README.md) · [Port register specification](../../design-document.md#puzzle-three-physical-patch-panel)

| Source, top to bottom | BCM GPIO | Port, top to bottom | BCM GPIO |
| --- | ---: | --- | ---: |
| Voice | 6 | 1 | 20 |
| Beacon | 12 | 2 | 16 |
| Sensor | 13 | 3 | 26 |
| Distress | 19 | 4 | 21 |
