# Puzzle 1 receiver

The receiver is a removable 150 × 105 mm assembly. A faceplate gives players access to the display, its two navigation buttons, and the joystick. The lower carrier takes the force from the controls and holds the electronics on their mounting holes. Four corner posts hold the two plates together.

| Laser file | Stock | Features |
| --- | --- | --- |
| [Receiver faceplate](receiver-faceplate.svg) | 3 mm laser-grade birch plywood | 44 × 33 mm Mini PiTFT opening, Ø30 mm stick opening, four cooler vents, four corner holes |
| [Receiver carrier](receiver-carrier.svg) | 6 mm laser-grade birch plywood | Pi 5 and Qwiic joystick mounts, two strain-relief slots, four corner holes |

Import both files at 1:1 in millimeters. Verify the outer contour is 150 × 105 mm before cutting. Every red line is a through cut. Run the holes and slots before the outline and set the kerf for your machine and stock. Both plates use Ø3.4 mm M3 clearance holes with centers 7 mm in from both adjoining edges.

## Assembly

1. Orient the carrier as drawn, with the front edge at the bottom. Mount the Raspberry Pi 5 on four insulating M2.5 standoffs. The GPIO header faces the rear edge, the USB-A and Ethernet ports face right, and USB-C faces the player. Keep these side exits clear for the actual plugs and their bends.
2. Connect the Mini PiTFT to the first 24 GPIO pins in its intended orientation. Support its mounting corner with a nylon spacer between the Pi and the display PCB and an M2.5 screw with a washer. That lets players use the two on-board buttons without levering the display on the header. Fit a compatible extended stacking header if the display needs to sit above the Pi connector housings or cooler. Check GPIO lead clearance with the patch harness plugged in.
3. Fasten the COM-15168 joystick PCB to the lower carrier through four matching board holes. Use M3 screws that pass freely through the board, washers, and equal-height nylon spacers. For plain spacers, run each screw through the carrier, spacer, and PCB, then secure it with a washer and locknut. The shaft is toward the rear and the long end of the PCB extends forward. Center the shaft in the round faceplate opening. Plug in the Qwiic cable, then secure its slack at the two carrier slots using a small cable tie.
4. Join the plates with four M3 posts and washers. Start with 26 mm between the top of the carrier and the underside of the face, then choose spacers based on the assembled height. Set the display glass about 1 mm below the top of the faceplate. Leave at least 1 mm clearance between the underside of the faceplate and the tallest parts covered by it, including cable plugs. Use a taller display header riser if those two clearances cannot be achieved together. Shim the joystick independently until its full sweep and downward press clear the face.
5. Secure the carrier to the case floor or rails through the four corner positions, with clearance under the carrier for fastener heads. Keep air and cable paths open at the sides. Check the lid closes over the stick and screen without loading either. For bench testing, the assembled module can sit on four nonslip feet.

## Fit check

The existing project calls the receiver hardware a Raspberry Pi 5, Adafruit Mini PiTFT #4393 with a 240 × 135 display, and SparkFun Qwiic joystick COM-15168. The complete Mini PiTFT opening is intentional because the full game uses both display buttons for navigation and reset. [Waveform hardware](../../waveform/README.md) · [Full-game controls](../../end-to-end/README.md)

The Pi footprint uses the 58 × 49 mm mounting pattern. The display window is centered over the #4393 PCB area indicated by Adafruit's Eagle layout and the matching Pi mounting corner. The standard screen PCB is approximately 38.6 × 24.5 mm, including access to the two physical buttons in the window. [Raspberry Pi mechanical drawing](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008347-DS-1-raspberry-pi-5-mechanical-drawing.pdf) · [Adafruit #4393](https://www.adafruit.com/product/4393) · [Adafruit Eagle layout](https://github.com/adafruit/Adafruit-Mini-PiTFT-240x135-TFT-PCB)

The joystick mount follows the 25.4 × 50.8 mm board outline and 20.32 mm hole spacing in the Eagle drawing. The carrier includes three pairs of holes to provide support positions on both sides of the stick and at the long end. Use the four points that match the board in hand. The centered Ø30 mm opening is a provisional fit for the cap and its sweep. [SparkFun Eagle layout](https://github.com/sparkfun/Qwiic_Joystick/blob/master/Hardware/Qwiic%20Joystick_Eagle/Qwiic%20Joystick.brd)

Before cutting the final stock, check the footprint against the assembled boards with a paper print or a scrap cut. Confirm both screen buttons are easy to press independently and together, every edge of the powered display is visible, and the joystick at all four extremes and while pressed can return to center. Then check the same motions with the cassette screwed into the case.

If your board or case differs, edit the dimensions and offsets at the top of [build_receiver.py](build_receiver.py) and run `python3 build_receiver.py` in this directory to regenerate both SVGs.
