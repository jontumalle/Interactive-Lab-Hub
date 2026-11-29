# Puzzle 2 decoder

The Ø100 mm symbol disk turns and clicks with the encoder. Two M3 screws attach it to the printed hub, which pushes directly onto the D shaft. The separate Ø150 mm number ring stays fixed to the case backer. The original game order is engraved clockwise. Align Triangle with 1 at Home.

| File | Fabrication | Part |
| --- | --- | --- |
| [decoder-shaft-fit.stl](decoder-shaft-fit.stl) | 3D print in mm | Three D-shaft fit plugs |
| [decoder-hub.stl](decoder-hub.stl) | 3D print in mm | Ø32 × 8.6 mm D-shaft hub |
| [decoder-face.svg](decoder-face.svg) | 3 mm laser-grade birch plywood | Symbol disk and number ring on one 268 × 160 mm sheet |
| [decoder-support.svg](decoder-support.svg) | 6 mm laser-grade birch plywood | 160 × 160 mm backer and 76 × 38 mm encoder tray |

Import the SVGs at 1:1 in millimeters. Verify the symbol disk measures Ø100 mm and the number ring measures Ø150 mm. Black shapes are filled engraving and red lines are through-cuts. Engrave first, then cut holes and the ring opening, then cut the outlines. The Ø105 mm ring opening gives the disk 2.5 mm nominal radial clearance. Test kerf and bolt fit with your stock.

## Print and fit the D shaft

1. Print the fit plugs flat as supplied with their openings facing up. Use the same filament and slicer settings for the plugs and the hub. Start with PETG, 0.2 mm layers, four perimeters and five top/bottom layers, with supports off. The blind socket has a short roof the printer can bridge.
2. The default shaft is **Ø6 mm round × 4.5 mm across the flat** with a **6 mm engagement depth**. The across-flat dimension runs from the flat to the opposite round side. Check both dimensions and the exposed length on your encoder with calipers. The defaults come from the Adafruit #5880 mechanical model, which shows about 7.3 mm of shaft beyond the bushing and a centered 25.4 mm PCB with a 20.32 × 20.32 mm hole pattern. [Adafruit #5880](https://www.adafruit.com/product/5880) · [Adafruit CAD](https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/5880%20Rotary%20Encoder%20I2C%20STEMMA%20QT)
3. The one-, two-, and three-dot plugs add 0.05, 0.15, and 0.25 mm, respectively, to both pocket dimensions. Start with the three-dot plug and work down to one that seats by hand, turns with no perceptible slip, and pulls off without stressing the board. The included hub uses the two-dot fit, **Ø6.15 × 4.65 mm**. Use the generator if another fit works better. If your shaft is shorter, reduce socket depth so the seated hub clears the bushing through the full encoder press while still engaging the flat.

## Assemble the dial

1. Fasten the encoder PCB through all four mounting holes to the laser-cut tray using **M2.5 screws, insulating standoffs, and washers**. Start with **5 mm** between the tray top and PCB underside. Keep the two Qwiic sockets facing the tray's long edges, clear of its end posts. Check the solder tails clear the tray. The tray supports the PCB at all four corners when the dial is pushed.
2. Hang the tray under the backer using two equal-height M3 posts. Start with **18 mm** between the backer's underside and the tray's top. The shorter posts raise the complete encoder and disk together. Use flush M3 flat-head screws from the top of the backer in the two holes under the disk. Four M3 mounts support the backer from the case. The suggested stack extends about **30 mm below the backer top** before fastener and cable clearances.
3. Bolt the ring to the backer through its four matching M3 holes. Fasten the symbol disk to the hub using two M3 × 12 mm low-profile screws, washers and locknuts. The broad, flat face of the hub goes against the bottom of the disk. The opening in the narrow boss faces the encoder. Push the assembled hub onto the shaft until it seats.
4. Aim for the **disk face to sit 4–6 mm above the fixed ring** at rest. With both faces cut from 3 mm stock, this is also the gap between the disk underside and backer. Adjust both tray posts equally to keep the disk level. Leave the hub fully seated on the D shaft. Press the engraved **PRESS** mark in the center and verify at least **1 mm** remains below the disk at full click and the hub still clears the bushing. Turn the disk through a full revolution and check that it clears the ring, clicks, and springs back. If the hub bottoms on the bushing before the switch clicks, check socket depth against the measured shaft length and click travel. Check the raised disk clears the closed case lid.
5. Align Triangle with 1. Follow the end-to-end app's one-turn calibration and confirm several dial presses at the same position before installing the assembly in the case. [Game controls](../../end-to-end/README.md)

## Adjust the files

The delivered SVGs and STLs can be used directly. To regenerate them, run [build_decoder.py](build_decoder.py) with Python 3, Pycairo, DejaVu Sans, NumPy, manifold3d, and trimesh. This example makes a tighter hub while preserving the plate drawings.

```sh
python3 build_decoder.py --fit-allowance 0.05 --output-dir /tmp/last-transmission-decoder
```

If you measure a different D shaft, pass `--shaft-diameter`, `--shaft-across-flat`, and `--socket-depth`, all in millimeters. Reprint the fit plugs before printing a revised hub.
