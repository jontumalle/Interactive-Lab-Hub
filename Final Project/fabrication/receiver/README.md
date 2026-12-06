# Puzzle 1 receiver

The receiver is a removable 150 × 105 mm assembly. The joystick hangs from the underside of the faceplate on a separate bracket. That lets you set its height relative to the player surface while setting the four corner posts for the Pi, TFT and wiring.

| Laser file | Stock | Features |
| --- | --- | --- |
| [Receiver faceplate](receiver-faceplate.svg) | 3 mm laser-grade birch plywood | 44 × 33 mm Mini PiTFT opening, Ø34 mm stick opening, four joystick bracket holes, four cooler vents, four corner holes |
| [Joystick bracket](receiver-joystick-bracket.svg) | 6 mm laser-grade birch plywood | 48 × 57 mm backer with four mounting holes each for the joystick PCB and faceplate posts |
| [Receiver carrier](receiver-carrier.svg) | 6 mm laser-grade birch plywood | Pi 5 mount, two strain-relief slots, four corner holes |

Import the SVGs at 1:1 in millimeters. Verify the two large plates measure 150 × 105 mm before cutting. Every red line is a through cut. Run the holes and slots before the outline and set the kerf for your machine and stock. Both large plates use Ø3.4 mm M3 clearance holes with centers 7 mm in from both adjoining edges. To retrofit the existing receiver, reuse the cut carrier, remove its old joystick fasteners, and cut the new faceplate and bracket.

## Assembly

1. Orient the carrier as drawn, with the front edge at the bottom. Mount the Raspberry Pi 5 on four insulating M2.5 standoffs. The GPIO header faces the rear edge, the USB-A and Ethernet ports face right, and USB-C faces the player. Keep these side exits clear for the actual plugs and their bends.
2. Connect the Mini PiTFT to the first 24 GPIO pins in its intended orientation. Support its mounting corner with a nylon spacer between the Pi and the display PCB and an M2.5 screw with a washer. That lets players use the two on-board buttons without levering the display on the header. Fit a compatible extended stacking header if the display needs to sit above the Pi connector housings or cooler. Check GPIO lead clearance with the patch harness plugged in.
3. Fasten the COM-15168 joystick PCB to the bracket through the four inner holes. Place the PCB between the bracket and faceplate, component-side up, with the cap toward the player and the long end of the PCB toward the rear. Use screws that pass freely through the PCB, washers, locknuts, and four matching insulating spacers between the PCB and bracket. Start with 3 mm spacers and check the solder joints have clearance underneath. Plug the Qwiic lead into the side facing the Pi.
4. Hang the bracket from the faceplate on four equal M3 spacers through the outer bracket holes. With 3 mm PCB spacers, try a **16 mm gap from the underside of the faceplate to the top of the bracket** as a starting point. Center the cap in the opening and adjust all four spacers together until the cap protrudes far enough to grip, tilts fully in all directions, clicks at center, and returns freely. Leave clearance around the cap during both tilt and press. Use low-profile heads on the face and check that the fasteners clear the stick and the carrier.
5. Join the faceplate and carrier with four equal M3 corner posts and washers. Choose this height on the assembled Pi with its cooler, display, and cable plugs installed. Leave at least 1 mm under the faceplate above covered hardware and under the suspended bracket and its fasteners. Set the display glass about 1 mm below the top of the faceplate and confirm access to both buttons. If the required corner gap recesses the display too far, raise the display on a compatible header and support spacer. Leave a service loop in the Qwiic lead, then tie it at the two carrier slots so you can lift the faceplate and unplug the joystick.
6. Secure the carrier to the case floor or rails through the four corner positions, with clearance under the carrier for fastener heads. Keep air and cable paths open at the sides. Check the lid closes over the stick and screen without loading either. For bench testing, the assembled module can sit on four nonslip feet.

## Fit check

The existing project calls the receiver hardware a Raspberry Pi 5, Adafruit Mini PiTFT #4393 with a 240 × 135 display, and SparkFun Qwiic joystick COM-15168. The complete Mini PiTFT opening is intentional because the full game uses both display buttons for navigation and reset. [Waveform hardware](../../waveform/README.md) · [Full-game controls](../../end-to-end/README.md)

The Pi footprint uses the 58 × 49 mm mounting pattern. The display window is centered over the #4393 PCB area indicated by Adafruit's Eagle layout and the matching Pi mounting corner. The standard screen PCB is approximately 38.6 × 24.5 mm, including access to the two physical buttons in the window. [Raspberry Pi mechanical drawing](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008347-DS-1-raspberry-pi-5-mechanical-drawing.pdf) · [Adafruit #4393](https://www.adafruit.com/product/4393) · [Adafruit Eagle layout](https://github.com/adafruit/Adafruit-Mini-PiTFT-240x135-TFT-PCB)

The joystick bracket uses the outer four holes of the 25.4 × 50.8 mm PCB, spaced 20.32 × 45.72 mm apart. The Ø34 mm opening is centered at (31, 78.4) mm from the faceplate's upper left, 25.4 mm toward the player from the original opening. Check the cap sweep and spacer stack on a scrap cut before cutting the final faceplate. [SparkFun Eagle layout](https://github.com/sparkfun/Qwiic_Joystick/blob/master/Hardware/Qwiic%20Joystick_Eagle/Qwiic%20Joystick.brd)

Before cutting the final stock, check the footprint against the assembled boards with a paper print or a scrap cut. Confirm both screen buttons are easy to press independently and together, every edge of the powered display is visible, and the joystick at all four extremes and while pressed can return to center. Then check the same motions with the cassette screwed into the case.

If your board or case differs, edit the dimensions and offsets at the top of [build_receiver.py](build_receiver.py) and run `python3 build_receiver.py` in this directory to regenerate the SVGs.
