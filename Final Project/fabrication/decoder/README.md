# Puzzle 2 decoder

The Ø100 mm symbol disk turns and clicks with the encoder. Two M3 screws attach it to the printed hub, which pushes directly onto the D shaft. The separate Ø150 mm number ring stays fixed to the case backer. The original game order is engraved clockwise. Align Triangle with 1 at Home.

| File | Fabrication | Part |
| --- | --- | --- |
| [decoder-shaft-fit.stl](decoder-shaft-fit.stl) | 3D print in mm | Three D-shaft fit plugs |
| [decoder-hub.stl](decoder-hub.stl) | 3D print in mm | Ø32 × 8.6 mm D-shaft hub for the two-dot fit |
| [decoder-hub-three-dot.stl](decoder-hub-three-dot.stl) | 3D print in mm | Ø32 × 8.6 mm D-shaft hub for the three-dot fit |
| [decoder-face.svg](decoder-face.svg) | 3 mm laser-grade birch plywood | Symbol disk nested inside the number ring on one 160 × 160 mm blank |
| [decoder-support.svg](decoder-support.svg) | 6 mm laser-grade birch plywood | 160 × 160 mm backer and 76 × 38 mm encoder tray |

Import the SVGs at 1:1 in millimeters. Verify the symbol disk measures Ø100 mm and the number ring measures Ø150 mm.

1. Set the black `ENGRAVE` group in `decoder-face.svg` to **filled engraving**. The preview should show eight etched symbols on the disk, starting with the triangle at the top and continuing clockwise through crescent, star, square, sun, wave, cross, and hexagon. The same operation etches the index marks, disk center label, and ring numbers.
2. Set the red `CUT` group to **through-cut**. Run the engraving first. Verify this cut order in the laser preview: bolt holes, Ø100 mm disk perimeter, Ø105 mm ring opening, then Ø150 mm ring perimeter.

The Ø105 mm ring opening gives the disk 2.5 mm nominal radial clearance. Test kerf and bolt fit with your stock.

## Print and fit the D shaft

1. Print the fit plugs flat as supplied with their openings facing up. Use the same filament and slicer settings for the plugs and the hub. Start with PETG, 0.2 mm layers, four perimeters and five top/bottom layers, with supports off. The blind socket has a short roof the printer can bridge.
2. The default shaft is **Ø6 mm round × 4.5 mm across the flat** with a **6 mm engagement depth**. The across-flat dimension runs from the flat to the opposite round side. Check both dimensions and the exposed length on your encoder with calipers. The defaults come from the Adafruit #5880 mechanical model, which shows about 7.3 mm of shaft beyond the bushing and a centered 25.4 mm PCB with a 20.32 × 20.32 mm hole pattern. [Adafruit #5880](https://www.adafruit.com/product/5880) · [Adafruit CAD](https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/5880%20Rotary%20Encoder%20I2C%20STEMMA%20QT)
3. The one-, two-, and three-dot plugs add 0.05, 0.15, and 0.25 mm, respectively, to both pocket dimensions. Start with the three-dot plug and work down to one that seats by hand, turns with no perceptible slip, and pulls off without stressing the board. The two-dot hub has a **Ø6.15 × 4.65 mm** socket. The three-dot hub has a **Ø6.25 × 4.75 mm** socket. Use the generator if another fit works better. If your shaft is shorter, reduce socket depth so the seated hub clears the bushing through the full encoder press while still engaging the flat.

## Assemble the dial

The support SVG lays out **two separate plywood parts**. In the case, the small tray sits directly below the center of the square backer.

| Where to look in the SVG | What mounts there |
| --- | --- |
| Square backer, center opening | The encoder shaft and hub sit on this axis. The opening gives the rotating hub clearance. |
| Square backer, two holes directly left and right of the opening | Two M3 posts connect the backer to the tray. The same holes are at the ends of the tray, 64 mm apart. |
| Square backer, four holes around the opening | The fixed number ring bolts here. |
| Square backer, four corner holes | The backer bolts to the case here. |
| Small tray, four center holes on a 20.32 × 20.32 mm square | The Adafruit #5880 encoder PCB bolts here, with the shaft pointing up. |

```text
                                  Rotating disk
                                        │
                           Ø37 mm opening / hub axis
Backer ───────────────────────●─────┐   │   ┌─────●─────────────────
                              │         │         │
                       M3 post│    Encoder PCB    │M3 post
                              │     │       │     │
                              │  PCB standoffs    │
Tray                       ───●───────────────────●───
```

1. Fasten the encoder PCB through all four mounting holes to the laser-cut tray using **M2.5 screws, insulating standoffs, and washers**. Start with **5 mm** between the tray top and PCB underside. Keep the two Qwiic sockets facing the tray's long edges, clear of its end posts. Check the solder tails clear the tray. The tray supports the PCB at all four corners when the dial is pushed.
2. Hang the tray under the backer using two equal-height M3 posts. Start with **18 mm** between the backer's underside and the tray's top. To size the posts for your hardware, fit the hub and disk to the encoder on the tray and measure from the tray top to the disk underside. Subtract the measured backer thickness and the desired disk gap (start with **5 mm**). That gives the post height. Use flush M3 flat-head screws from the top of the backer in the two holes under the disk.
3. Bolt the ring to the backer through its four matching M3 holes. Fasten the symbol disk to the hub using two M3 × 12 mm low-profile screws, washers and locknuts. The broad, flat face of the hub goes against the bottom of the disk. The opening in the narrow boss faces the encoder. Push the assembled hub onto the shaft until it seats.
4. Aim for the **disk face to sit 4–6 mm above the fixed ring** at rest. With both faces cut from 3 mm stock, this is also the gap between the disk underside and backer. Adjust both tray posts equally to keep the disk level. Leave the hub fully seated on the D shaft. Press the engraved **PRESS** mark in the center and verify at least **1 mm** remains below the disk at full click and the hub still clears the bushing. Turn the disk through a full revolution and check that it clears the ring, clicks, and springs back. If the hub bottoms on the bushing before the switch clicks, check socket depth against the measured shaft length and click travel. Check the raised disk clears the closed case lid.
5. Align Triangle with 1. Follow the end-to-end app's one-turn calibration and confirm several dial presses at the same position before installing the assembly in the case. [Game controls](../../end-to-end/README.md)

## Adjust the files

The delivered SVGs and STLs can be used directly. To regenerate them, run [build_decoder.py](build_decoder.py) with Python 3, Pycairo, DejaVu Sans, NumPy, manifold3d, and trimesh. This example makes a tighter hub while preserving the plate drawings.

```sh
python3 build_decoder.py --fit-allowance 0.05 --output-dir /tmp/last-transmission-decoder
```

If you measure a different D shaft, pass `--shaft-diameter`, `--shaft-across-flat`, and `--socket-depth`, all in millimeters. Reprint the fit plugs before printing a revised hub.
