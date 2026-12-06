# The Last Transmission fabrication

[Print the four-page maker lab build guide](build-guide.pdf). It starts with the encoder, then covers the patch panel, receiver, wiring, and a self-guided playthrough. Regenerate it with `python3 build_guide.py` from this folder using ReportLab and DejaVu Sans.

[Clamshell case cut files and assembly](case/README.md) covers the outer box, a lid-mounted 7-inch display, and speaker and microphone placement.

| Puzzle | Fabrication files | Case footprint |
| --- | --- | --- |
| 1. Receiver | [Faceplate](receiver/receiver-faceplate.svg), [electronics carrier](receiver/receiver-carrier.svg), and [joystick bracket](receiver/receiver-joystick-bracket.svg) | 150 × 105 mm |
| 2. Decoder | [D-shaft hub](decoder/decoder-hub.stl), [shaft fit plugs](decoder/decoder-shaft-fit.stl), [symbol disk and number ring](decoder/decoder-face.svg), and [backer and encoder tray](decoder/decoder-support.svg) | 160 × 160 mm |
| 3. Patch panel | [12 mm stepped-jack patch panel](patch-panel/patch-panel-12mm.svg) and [jack and button fit coupon](patch-panel/patch-panel-fit-coupon.svg) | 175 × 152 mm |

The files are sized in millimeters. Import laser SVGs at 100% and verify a known dimension. Black is filled engraving. Red is a through-cut. Run the engraving before cutting and inner cuts before outer contours. Import the two STLs in millimeters.

The receiver's screen and Pi mount to a rigid lower carrier. The joystick hangs from the faceplate on its own bracket so its cap height can be set independently of the Pi. The faceplate and carrier connect at four corners so operating the controls loads the case mounts. Keep both Mini PiTFT buttons accessible for clue navigation, report choices, and reset. The decoder has a separate support tray under its stationary backer. The patch panel fastens around its sides and leaves access to the jack nuts and wiring with the panel removed.

Clip the attribute legend in the lid above the decoder and keep a removable copy of the blank field notes near the patch panel. Both are on page 5 of the [player printables](../output/pdf/last-transmission-player-templates.pdf). The screen displays the encrypted dispatch after a correct dial press. The port register is engraved on the patch panel.

The three assemblies have independent footprints. Lay out paper templates in the actual case before drilling mounting rails or cutting final stock. Check the lid over the joystick cap, the dial and all plugged-in cables. Use the decoder shaft-fit plugs and patch-panel coupon with the actual hardware. [Receiver assembly](receiver/README.md) · [Decoder assembly](decoder/README.md) · [Patch-panel assembly](patch-panel/README.md)
