# Last Transmission clamshell case

The cut set makes a bench-top briefcase from 6 mm laser-grade birch plywood. The closed shell is nominally **562 × 252 × 168 mm**, excluding hinges and latches. Both halves are **550 × 240 mm inside**. The base has 112 mm walls and the lid has 44 mm walls. Use the three existing removable assemblies in the base, with the Hosyond 7-inch HDMI touchscreen and the printed attribute legend in the lid.

[Open the lid and base placement drawing](06-placement-guide.svg). Use it for layout only. Dimensions are nominal until the hardware is dry-fitted.

**Let the short HDMI cable set the screen position.** In the bench setup, both Hosyond plugs project from the screen's right edge when viewed from the front, and the Pi end has a straight HDMI adapter. Start with the screen low and left in the lid and keep the space to its right open. Route both leads down from that side to the rear hinge line, then back along the receiver's right side. With the existing receiver orientation, the Pi's micro-HDMI socket faces the player. Leave room for the full adapter, plug and first cable bend on that side of the Pi. Tape the rails in place and use the actual connected hardware to find the mounting position.

## Shell cut list

Cut **two of each SVG** from measured 6 mm plywood. Import at 100% in millimeters and verify the first skin measures 562 × 252 mm. Red is the through-cut. Each file contains one simple perimeter. Three usable 600 × 450 mm sheets are enough for the shell outlines with layout margins. Cut one skin, one base long wall and one lid long wall on each of the first two sheets. Arrange the four end walls on the third sheet. Keep scrap for mounting rails and drill tests. Use the same cut list with a saw if the laser bed cannot take the full skin.

| SVG | Size in mm | Quantity |
| --- | --- | ---: |
| [01-floor-and-lid-skins.svg](01-floor-and-lid-skins.svg) | 562 × 252 | 2 |
| [02-base-long-walls.svg](02-base-long-walls.svg) | 562 × 112 | 2 |
| [03-base-end-walls.svg](03-base-end-walls.svg) | 240 × 112 | 2 |
| [04-lid-long-walls.svg](04-lid-long-walls.svg) | 562 × 44 | 2 |
| [05-lid-end-walls.svg](05-lid-end-walls.svg) | 240 × 44 | 2 |

The outlines keep the interior clear span fixed. If your material measures 5.8 mm or you need different wall heights, regenerate before cutting. Use a fresh output folder to keep the stock versions distinct.

```sh
python3 build_case.py --stock 5.8 --base-height 112 --lid-height 44 --output-dir /tmp/last-transmission-case
```

## Other files to bring

| Assembly | Files |
| --- | --- |
| Receiver | [Faceplate (3 mm)](../receiver/receiver-faceplate.svg), [carrier (6 mm)](../receiver/receiver-carrier.svg), and [joystick bracket (6 mm)](../receiver/receiver-joystick-bracket.svg). The 44 × 33 mm opening is for the Mini PiTFT and its physical buttons. |
| Lid display | [Hosyond 7-inch holder and mounts](hosyond/README.md), with STL files and fit checks. |
| Decoder | [Face (3 mm)](../decoder/decoder-face.svg), [support (6 mm)](../decoder/decoder-support.svg), [shaft-fit plugs](../decoder/decoder-shaft-fit.stl), [two-dot hub](../decoder/decoder-hub.stl), [three-dot hub](../decoder/decoder-hub-three-dot.stl). Print one hub after fitting the plugs. |
| Patch panel | [12 mm jack faceplate](../patch-panel/patch-panel-12mm.svg), [fit coupon](../patch-panel/patch-panel-fit-coupon.svg), and [solder and wiring guide](../patch-panel/solder-guide.md). Confirm jack and button fit in scrap. |
| Printed clues | [Player printables](../../output/pdf/last-transmission-player-templates.pdf), page 5 for the attribute legend and field notes. |

## Assemble and fit

1. **Dry-fit the electronics first.** Plug in the selected display, Pi supply, Qwiic chain and audio. Keep the Mini PiTFT or the two navigation buttons reachable. This revision assumes the Mini PiTFT sits in its existing faceplate window, either above the cooler on a riser or on a separately supported bracket behind that window. Adjust the faceplate-mounted joystick for full throw and a free click, then check that the case lid clears the cap. See the [receiver assembly guide](../receiver/README.md). If an off-board Mini PiTFT sits outside that window, position it on a scrap bracket and transfer-drill its actual mounting hole.
2. **Make two shallow trays.** The long walls run the full width and the end walls fit between them. Sit the walls on each full-size skin. Use square hardwood cleats, glue and short screws into the cleats. Fit the front base wall with screws so it can come off for drilling and audio access. Use backing blocks or through-bolts with washers where the hinges, lid stay and latches load the thin plywood. Leave the lid free to open about 100–105° with a stay. Verify the case is stable with the display mounted before letting go of the lid.
3. **Mount the three assemblies on separate supports.** Start the receiver, decoder and patch panel approximately 13, 178 and 353 mm from the inside left wall and 25 mm from the inside rear wall, as shown in the placement drawing. Transfer-drill them after checking connectors and hand clearance. Bring the playing surfaces close to the base rim so the walls clear the joystick and dial in use. Keep the patch panel on rigid rails so plugging cables loads the rails. Check the jack terminals, button PCB and harness underneath with the patch panel seated. Route wires around the edge of the decoder tray, outside the wheel's rotation and press path.
4. **Fit the short HDMI cable before drilling the lid rails.** With both cables plugged in, temporarily hold the screen low on the left and cycle the lid from closed to its fully open stop. Use a gentle bend at the hinge below the display plugs, with enough slack at every angle that neither plug takes a load. Check that the cable stays out of the closing seam and clears the controls. If it pulls, slide the screen closer to the hinge or shift the whole receiver slightly rearward on its rails and repeat the clearance checks. If the shortest clear route still pulls, use a longer micro-HDMI-to-HDMI cable. Once the route works, mark the two removable rails and transfer the screen's actual mounting holes. Use insulating spacers if its PCB is exposed. Strain-relieve the cables in the base and lid. Clip the legend to the right half of the lid.
5. **Mount the existing speaker at the front left.** Keep its enclosure intact. Use a padded strap or small screwed cradle and aim the speaker's own grille toward the player. Hold it in position and mark a matching opening or slots on the removable front wall. Drill with the speaker and electronics removed. Leave volume controls and connectors accessible. If the speaker has its own elevated feet or a downward grille, keep its original air gap and aim that opening toward the player instead.
6. **Test the mic from the player's position first.** For the small USB mic already on the Pi, leave it plugged in if its pickup opening has a clear path through a nearby vent or opening and the fan is quiet on a test recording. Keep material away from the pickup opening and leave room to unplug it. If it sounds muffled or picks up the fan or speaker, use a short USB-A male-to-female extension and clip the mic behind its own opening toward the front right. Support the mic body and the extension socket so the mic is easy to remove. Transfer the opening after locating the capsule on the actual mic.
7. **Finish the cable exits after the dry fit.** Mark a rear or side exit big enough for the actual unplugged DC and USB connectors and add a grommet or smooth edge and a cable clip. Leave intake and exhaust openings around the cooler. With patch leads removed, bring the lid down onto sample spacers and verify the glass, plugs, joystick and decoder have at least 5 mm between opposing parts before latching. Store loose patch leads clear of the glass. Keep mains adapters outside the case.

## Check before shopping

- **Case:** enough approved 6 mm stock, scrap hardwood cleats, wood glue, short screws, two small hinges, a lid stay and two latches if the case will be carried closed. Pick matching mounting screws and washers for the screen; measure first.
- **Controls:** patch jacks, green button, joystick, encoder and existing soldered harness. For the incomplete Perma-Proto harness, count to eight 1 kΩ series resistors, check eight GPIO leads, and bring heat-shrink, cable clips, and M2.5/M3 standoffs and fasteners. The temporary 127 mm transmitter riser stays on the bench.
- **Display:** Bring the Hosyond 7-inch HDMI touchscreen, the micro-HDMI adapter and HDMI cable, and the USB touch/power data cable that worked on the bench. The Pi uses its own USB-C supply. With both monitor cables plugged in, use the actual mounting holes to mark the lid rails and check the cable bends at the hinge. Bring the Mini PiTFT and the bench-tested GeeekPi GPIO splitter for the current game build. Measure the assembled stack over the Active Cooler before selecting the receiver spacers.
- **Audio:** bring the existing speaker and mic. Buy the short USB-A extension only if the mic needs moving. A reusable strap, foam scrap and cable clips can come from the lab.

Run a complete session before sealing anything. Use `aplay -L` and `arecord -L` to identify the speaker and mic. Do a short recording with the case open and the fan in its normal position, then check the green Transmit button and the report interaction. The game has a two-button report fallback. The current end-to-end build renders to the Mini PiTFT over SPI. Showing the Raspberry Pi OS desktop over HDMI proves the monitor connection. Use the Mini PiTFT for the current game build until a desktop display output is available. [Game hardware and audio options](../../end-to-end/README.md)
