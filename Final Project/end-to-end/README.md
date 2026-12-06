# The Last Transmission on the Pi

This app runs a self-guided session from waveform recovery to the final
transmission. The player has intercepted proof that Vale, Chief of Field
Operations, gave a rival spy service the names of the agency's undercover
agents and is sending them into a trap. The player must warn Director Ellis
before the team arrives.

Put the attribute legend and blank field notes from page 5 of the
[player printables](../output/pdf/last-transmission-player-templates.pdf) by the
wheel. Use the engraved port register beside the jacks or the larger printout on
page 7. A correct decoder press reveals both encrypted dispatch pages.

## Hardware and launch

Enable SPI and I²C on the Pi. Use the Mini PiTFT, Qwiic joystick, push-capable
seesaw encoder, green SparkFun Qwiic button, USB speaker, and eight-socket GPIO
patch panel. The encoder switch is seesaw pin 24. The Mini PiTFT buttons are Pi
BCM 23 and 24. Those are separate pin namespaces.

| Patch socket | Voice | Beacon | Sensor | Distress | Port 1 | Port 2 | Port 3 | Port 4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pi BCM GPIO | 6 | 12 | 13 | 19 | 20 | 16 | 26 | 21 |

Use the bench prototype's series protection (1 kΩ between each GPIO and its
socket), and passive patch cables. The scanner drives one node low at a time
while the remaining nodes use input pull-ups.

From the repository root on the Pi:

```sh
cd "Final Project/end-to-end"
sudo apt install alsa-utils espeak-ng fonts-dejavu-core
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install -r requirements-pi.txt
bash run_pi.sh
```

The launcher temporarily takes over the display from `piscreen.service` when
that service is active. Run this app by itself so it has exclusive use of the
screen and panel pins. Release the joystick before launch. The initial chime
checks the configured audio output.

- The green button defaults to I²C address `0x6f`, and the encoder to `0x36`.
  Use `--green-address 0x6e` if the green button was reassigned in the lab.
- Audio uses the Pi’s default output. Select the USB speaker there, or use
  `aplay -L` and pass an output name with `--audio-device`.
- [The radio script](radio-script.json) contains the dialogue and performance
  directions. The Fish Audio Drama 3 recordings play locally from `radio-audio/`.
  Hannah voices the briefing. Ethan plays Ellis, including the update to Control
  heard after the first waveform. The game applies the radio effects and levels on launch.
  If a recording is missing, Flite or eSpeak reads the line from the script.
- For spoken reports, install `pocketsphinx`, use `arecord -L` to find the
  capture device, and pass it with `--mic-device`. The test rig uses
  `bash run_pi.sh --mic-device plughw:CARD=Device,DEV=0`. The two screen
  buttons can submit a report on any rig.
- Use `--swap-screen` if the screen buttons run in reverse order, or
  `--invert-x` / `--invert-y` if the stick axes run backward.

## Use the 7-inch HDMI screen

Log in to the Pi desktop with the 7-inch screen connected over HDMI. Install
`python3-tk` if the Pi does not already have it, then launch from this directory:

```sh
bash run_pi.sh --console
```

The fullscreen HDMI radio terminal shows wheel setup, the briefing, diagnostic
records, dispatches, patch status, and the final report. It indicates when Ellis
is connected and when the microphone is open. During tuning, use the joystick
and the waveform on the Mini PiTFT. The Mini PiTFT also shows the full-screen
reset instructions, hold progress, and reset confirmation. Its two physical
buttons still handle browsing, reporting, and reset. The HDMI screen is display-only.

On the Hosyond's native 1024 × 600 mode, the game is centered in an 880 × 495
pixel area with a black surround. This gives the game clearance inside the
[printed holder's opening](../fabrication/case/hosyond/README.md). With the
screen installed, check that all four edges of the game area are visible.

If you launch over SSH, the launcher uses the logged-in Pi desktop on `:0` by
default. Set `DISPLAY` if your desktop uses another display. Press Escape in the
fullscreen window or Ctrl+C in the terminal to exit. Omit `--console` for a
Mini PiTFT-only session.

## Wheel setup

On the first launch, align Triangle to 1 and press the dial. Turn the wheel
exactly one full clockwise revolution, stop at the same alignment, and press
again. The game saves the turn size and direction in
`~/.config/last-transmission/wheel-36.json` at the default encoder address. It
uses `$XDG_CONFIG_HOME` when set. Future launches and player resets start at
the briefing.

To recalibrate, hold both Mini PiTFT buttons for two seconds during the
briefing. The setup screen opens and the previous calibration stays saved
until the new one finishes. Park the wheel at Triangle to 1 before removing
power from the case. The stored turn size survives power loss, while the
relative encoder starts counting from zero at its current physical position.
If the wheel was elsewhere when powered on, recalibrate during the briefing.

## Player flow

1. Leave the leads plugged straight across or unplug them. The case plays the
   mission briefing and opens the receiver automatically.
   Tune both waves with the joystick. Release the stick on a match to lock it.
   The first lock plays chatter and reveals diagnostic record A. When the
   chatter ends, the receiver opens the second signal. The second lock brings
   Ellis onto the line and reveals diagnostic record B.
   After the second match, both records appear together. The screen buttons
   can also open either record individually.
2. Turn the decoder to the setting that satisfies both records, then press the
   wheel. A correct setting opens Dispatch A. Press the bottom screen button
   for Dispatch B, then again for the patch screen. Use either screen button
   to revisit the dispatch or diagnostic records while patching.
3. Leave the wheel at the confirmed setting. Read the number opposite each
   dispatch symbol, then look that number up in the attribute legend. Use the
   field notes to keep track of each source and the port register to choose its
   port. Connect every source and use each port once.
4. Press green to check the settled cable map and open the voice channel.
   With a microphone, hold green and say “Cancel the mission” or “Proceed
   with the mission,” then release. The top and bottom screen buttons send
   the same reports. Either choice ends the game. Canceling recalls the team.
   Proceeding ends with the team missing its check-in. An unclear report
   keeps the line open so you can try again.
   Speech recognition runs locally and discards each recording after checking it.
   Hold both screen buttons for two seconds to reset the session.
   Put the leads back in their starting positions and return the wheel to
   Triangle to 1 before passing it to the next player.

Distinct cues mark setup, new records, clue navigation, decoder unlock, cable
changes, and completion. Invalid or premature actions, rejected alignments,
unstable wiring at submission, invalid wiring, and rejected routes share a
failure sound and have on-screen feedback. Waveform tuning is continuous;
players get the lock cue when a centered match holds for one second.

## Modules and checks

- `game.py` applies the puzzle rules and emits feedback events.
- `inputs.py` debounces buttons and cable changes. `pi.py` reads the physical
  devices and sends frames to the display.
- `screen.py` renders the current stage or clue. `console.py` presents the
  optional HDMI view. `audio.py` mixes and plays the radio dialogue, static,
  and feedback cues. `run.py` owns the app loop and cleanup.

Run `python -m unittest -v` in this directory with Pillow installed. The tests
exercise the full session, the automatic dispatch reveal and browsing, all 24
complete patch permutations, both report endings, rejected actions, wheel
wraparound, and reset input. On the Pi, verify each control and confirm that the
wheel alignment survives a press. Test both endings with the screen buttons and
check reset after each one. If a microphone is connected, also test both spoken
reports and check that an unclear report leaves the line open.
