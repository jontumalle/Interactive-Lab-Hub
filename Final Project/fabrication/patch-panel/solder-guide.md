# Patch panel to Raspberry Pi solder guide

Mount the Adafruit resistor board on insulating standoffs under or beside the patch panel. Keep the eight jack leads short. Run eight wires directly from the resistor board along a fixed case wall, past the decoder wheel, and into the Pi’s exposed GPIO header. Each wire ends in a 2.54 mm female socket that slips onto its Pi pin.

Reuse any male-to-female or female-to-female GPIO jumpers long enough for the route. Keep one female socket and cut and strip the board end. If your existing jumpers are short, extend them with stranded wire and insulate each splice with heat-shrink. An inline connector is optional and only makes it easier to remove the panel. [Example of a female GPIO jumper](https://www.adafruit.com/product/266)

![Top-down cutaway of the eight-wire harness clipped along the fixed rear wall behind the decoder wheel](harness-route.png)

## Find the solder pads

![Actual project Perma-Proto with the exact jack wire holes in blue, Pi wire holes in green, and the four proposed port resistors above the center gap](actual-board-solder-map.png)

With the board name upright, the four visible resistors have legs at **B1–B3, B6–B9, B12–B15, and B18–B21**. Use these for Voice, Beacon, Sensor, and Distress. Their wire holes are in row **D** in the matching numbered columns. The four port channels use new 1 kΩ resistors in row **H** and matching wire holes in row **J**. The copper connects A–E within a numbered column and F–J within a numbered column. Those two groups are isolated, so columns 1, 6, 12, and 18 can be reused above the gap. Leave the red and blue power rails empty. [Adafruit half-size Perma-Proto layout](https://www.adafruit.com/product/1609)

![Banana jack solder lug and electrical sketch of how to find the two pads connected to a resistor](solder-jack-and-board.png)

1. Shut down and unplug the Pi. Disconnect the harness and remove all player patch cords.
2. Set the meter to resistance and measure across each installed resistor. Expect about **1 kΩ**. A reading close to 0 Ω means the legs share copper or have a solder bridge. Fix that before wiring the channel.
3. Pick one free hole on the same copper group as each resistor leg. A suitable hole should read near **0 Ω** to its own leg and about **1 kΩ** to the opposite leg. Use the meter to trace the actual groups on your board before soldering. The resistor can face either way. If no free pad connects to a leg, confirm the board layout before choosing a solder point.
4. Label the resistors by jack name. Each channel uses two copper groups of its own. If two channels share a copper group, move one leg to an unused group before proceeding. Leave the Perma-Proto power rails unused. The passive jack harness carries eight GPIO signals only. The Pi supplies the input pull-ups internally.

```text
One channel, repeated eight times

jack terminal ─ short lead ─ pad A ─ [1 kΩ] ─ pad B ─ harness ─ Pi GPIO
                            │                 │
                      same copper as    same copper as
                      resistor leg 1    resistor leg 2
```

## Match each jack to a Pi pin

![Direct wire to the Pi using a female jumper socket and the physical pin map for all eight jacks](solder-plug-and-pi.png)

Read the jack labels from the player side before tagging the rear terminals. The two columns swap sides when you flip the panel. The wire numbers are optional labels for both ends of the harness. The physical pin column tells you where to plug the female sockets on the Pi.

| Jack | Wire label | 1 kΩ resistor legs | Hole for jack wire | Hole for Pi wire | BCM GPIO | Pi physical pin |
| --- | ---: | --- | --- | --- | ---: | ---: |
| Voice | 1 | B1–B3 | D1 | D3 | 6 | 31 |
| Beacon | 2 | B6–B9 | D6 | D9 | 12 | 32 |
| Sensor | 3 | B12–B15 | D12 | D15 | 13 | 33 |
| Distress | 4 | B18–B21 | D18 | D21 | 19 | 35 |
| Port 1 | 5 | H1–H4 | J1 | J4 | 20 | 38 |
| Port 2 | 6 | H6–H9 | J6 | J9 | 16 | 36 |
| Port 3 | 7 | H12–H15 | J12 | J15 | 26 | 37 |
| Port 4 | 8 | H18–H21 | J18 | J21 | 21 | 40 |

Locate physical pin 1 on the Pi or run `pinout` on Raspberry Pi OS to orient the header. The Mini PiTFT’s 2×12 connector leaves these eight pins exposed. The table follows the running game’s socket order. [Raspberry Pi 40-pin header](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#40-pin-gpio-header) · [Mini PiTFT pinout](https://learn.adafruit.com/adafruit-mini-pitft-135x240-color-tft-add-on-for-raspberry-pi/pinouts) · [Game GPIO assignments](../../end-to-end/pi.py)

## Solder and route the harness

![Actual banana jack showing the rear hole for soldering and the tab width to measure for a push-on connector](actual-banana-jack-terminal.png)

1. Dry-fit the panel, wheel and Pi in the case. Use a string to measure the route along the stationary side or back wall, including the bends and a small service loop at each end.
2. Use flexible 24–26 AWG stranded hookup wire. Label both ends of each conductor before bundling it. Solder a short lead from each jack terminal to its resistor’s jack-side pad. For solder lugs, slide on heat-shrink first, secure the stripped wire through the lug, heat the lug and wire together, and feed solder into the joint. Let the joint cool, then cover the bare terminal with heat-shrink. For screw terminals, clamp the wire in the terminal. At the Perma-Proto, feed the lead through the checked hole, solder from the copper side and trim the tail. [Adafruit through-hole soldering](https://learn.adafruit.com/adafruit-guide-excellent-soldering/making-a-good-solder-joint)
3. Solder the stripped end of each prepared jumper lead to its resistor’s Pi-side pad. Label the female end with the jack name and physical Pi pin number. Slip the female socket onto the assigned Pi header pin after the meter checks.
4. Clip the bundle to the case near both assemblies and alongside the decoder. Leave slack at the plugs so lifting the panel or unplugging the harness does not pull the solder joints. Keep the bundle out of the disk gap, center opening, encoder tray area, and lid hinge. If the harness passes through a divider, protect it with a grommet. Rotate the wheel fully, press and release it, and close the lid with the harness in place.
5. Connect the green Transmit button via the four-wire Qwiic/STEMMA QT bus. The decoder encoder can pass that bus through its second QT socket, so the button can plug into the wheel assembly while the eight GPIO wires pass around it. Keep enough slack at each QT plug for service and anchor the cable to fixed structure. [Decoder mounting and clearance](../decoder/README.md) · [Game hardware guide](../../end-to-end/README.md#hardware-and-launch)

If solder beads up on the banana jack, clean the metal around the hole and use electronics-grade rosin flux. Secure the wire through the hole and put the flat of a tinned chisel tip against the tab and wire together. Feed solder into the heated joint. Let the jack cool between attempts to protect the plastic around the tab. [Adafruit soldering technique](https://learn.adafruit.com/adafruit-guide-excellent-soldering/making-a-good-solder-joint)

If the jack tab accepts a push-on terminal, crimp a matching insulated female quick-disconnect to a short stranded lead and solder only the other end to the board. Measure the tab's width and thickness and choose a receptacle rated for those dimensions and for your wire gauge. For a 6.35 × 0.81 mm tab, one example is a 22–18 AWG receptacle crimped to a 22 AWG lead. Check that the connector seats firmly before wiring all eight. [Example receptacle dimensions](https://www.te.com/en/product-5-520263-2.html)

![Illustrated female quick-disconnect seated over the project's banana jack tab, showing the wire barrel and the red crimp die to use](attached-crimp-jack.png)

For a ¼-inch tab, the Gardner Bender **15-151F** is a red insulated female quick-disconnect. Confirm it seats snugly on the actual blade before committing to this size. For its 22 AWG lead, use the **red 22–16 AWG die** of a Klein **3005CR** insulated-terminal crimper. Strip the lead to suit the terminal, crimp the narrow wire barrel, tug gently on the wire to check the crimp, and push the socket onto the jack. [Gardner Bender terminals at Home Depot](https://www.homedepot.com/p/202523072) · [Klein crimper at Home Depot](https://www.homedepot.com/p/306884697) · [Klein die sizes](https://www.kleintools.com/catalog/combination-cutting-tools/ratcheting-crimper-10-22-awg-insulated-terminals)

## Test before committing the cable clips

With the harness and Qwiic leads unplugged from the Pi and all player patch cords removed:

| Meter check | Expected reading |
| --- | --- |
| Front contact of each banana jack to its labeled Pi-end female contact | About 1 kΩ |
| Each jack to any other jack, or any two different Pi-end contacts | Open circuit |
| One passive patch cord inserted between two jacks, measured at their two Pi-end contacts | About 2 kΩ |

Use resistance mode for the 1 kΩ and 2 kΩ checks. A near-zero reading on a single channel points to a bypassed resistor. An open reading on a single channel points to a bad joint, terminal, or connector contact. If you see cross-channel continuity with the cords removed, inspect the copper groups and solder joints for shared pads or stray strands.

Once the meter checks pass, remove the test cord, plug the female contacts onto the marked Pi pins, connect the QT cable, and power up. Run the existing patch demo from the project checkout on the Pi:

```sh
cd "Final Project/patch-panel"
bash run_demo.sh
```

Start with all jacks empty. Test one straight-across pair at a time (Voice–1, Beacon–2, Sensor–3, Distress–4), plugging and unplugging each while checking the displayed labels. Then install the game solution (Voice–2, Beacon–3, Sensor–4, Distress–1). Verify that the display recognizes it and the reading holds while you turn and press the wheel. Stop the demo with Ctrl+C before starting the full game. At the patch stage, verify that pressing the green Transmit button accepts the same wiring. [Patch demo](../../patch-panel/demo.py) · [Full game](../../end-to-end/README.md)
