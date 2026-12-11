# The Last Transmission on the Pi

This app runs a self-guided session from waveform recovery to the final
transmission. The player has intercepted proof that Vale, Chief of Field
Operations, gave a rival spy service the names of the agency's undercover
agents and is sending them into a trap. The player must warn Director Ellis
before the team arrives.

Put the operator handout by the wheel. Use the attribute legend and field
notes on page 5 of the [player printables](../output/pdf/last-transmission-player-templates.pdf).
For the port register, use the engraved panel beside the jacks or the larger
printout on page 7.

## Hardware and launch

Enable SPI and I²C on the Pi. Use the small receiver display, Qwiic joystick, push-capable
seesaw encoder, green SparkFun Qwiic button, USB speaker, and eight-socket GPIO
patch panel. The encoder switch is seesaw pin 24. The small receiver display buttons are Pi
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
sudo apt install alsa-utils espeak-ng fonts-dejavu-core python3-tk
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
  Flite or eSpeak reads the spoken game-over messages and any missing recordings.
- For spoken reports, install `pocketsphinx`, use `arecord -L` to find the
  capture device, and pass it with `--mic-device`. The test rig uses
  `bash run_pi.sh --mic-device plughw:CARD=Device,DEV=0`. The two screen
  buttons can submit a report on any rig.
- Use `--swap-screen` if the screen buttons run in reverse order, or
  `--invert-x` if the joystick moves the wave spacing in the opposite direction.
- Use `--session-seconds` to change the eight-minute mission timer or
  `--success-reset-seconds` to change the 30-second wait after the spoken
  success ending.

## Use the 7-inch HDMI screen

Log in to the Pi desktop with the 7-inch screen connected over HDMI. The
launcher opens the fullscreen radio console by default. It shows the timer,
both diagnostic records at the decoder, both dispatches during patching, and
the final report. Tune the waves on the small receiver screen. The HDMI screen
is display-only. Use the receiver's two physical buttons for report choices and
to hold for a manual reset.

On the Hosyond's native 1024 × 600 mode, the game is centered in an 880 × 495
pixel area with a black surround. This gives the game clearance inside the
[printed holder's opening](../fabrication/case/hosyond/README.md). With the
screen installed, check that all four edges of the game area are visible.

If you launch over SSH, the launcher uses the logged-in Pi desktop on `:0` by
default. Set `DISPLAY` if your desktop uses another display. Press Escape in the
fullscreen window or Ctrl+C in the terminal to exit. Launch with
`bash run_pi.sh --receiver-only` to use the small receiver screen with
button-operated clue browsing. Both display options use the same start button,
mission timer, and restart rules.

## Wheel setup

On the first launch, align Triangle to 1 and press the dial. Turn the wheel
exactly one full clockwise revolution, stop at the same alignment, and press
again. The game saves the turn size and direction in
`~/.config/last-transmission/wheel-36.json` at the default encoder address. It
uses `$XDG_CONFIG_HOME` when set. The start screen appears after calibration.
Player resets preserve the wheel calibration and its current position.

To recalibrate, hold both receiver screen buttons for two seconds at the start
screen. The previous calibration stays saved until the new one finishes.
Before a power cycle, park the wheel at Triangle to 1. The stored turn size
survives power loss, while the relative encoder starts from zero at its
current position. If the wheel was elsewhere when the encoder powered on,
recalibrate from the start screen.

To measure wheel repeatability, close the game and run
`.venv/bin/python check_encoder.py` from this directory. Align Triangle to 1,
record one clockwise reference turn, then try three clockwise and three
counterclockwise turns. Press and release the dial at Triangle to 1 after
each turn. The test reports the count and any movement during the press
without changing the saved calibration. Press Escape to exit, or add
`--terminal` to run without HDMI and exit with Ctrl+C.

## Player flow

1. Press the green button to hear the briefing and start the mission timer.
   Move the joystick left or right to match the wave spacing on the receiver.
   A signal locks as soon as it enters the matching range. The first lock
   reveals diagnostic record A and plays chatter. The second lock brings Ellis
   onto the line and shows both records together.
2. Move from the joystick to the decoder wheel. Turn it until the numbers
   beside Triangle and Moon satisfy both records, then press the dial. The
   console shows both dispatches and highlights the setting if the wheel moves.
3. Read each dispatch symbol's number on the wheel and use the operator
   handout to find its trait. For example, Star at 5 means Any delay. Use the
   port register to find a port that meets all of a source's requirements,
   using each port once. Connect all four sources and press green to check the
   cable map. Fix and retry rejected connections.
4. Hold green, say “Cancel the mission” or “Proceed with the mission,” and
   release, or use the top or bottom receiver screen button to report.
   An unclear report keeps the line open for another try.
   Speech recognition runs locally and discards each recording after checking it.
5. The speaker announces the end of the game. A successful session returns to
   the start screen 30 seconds after the spoken ending. After a timeout,
   press the green Transmit button to reset to the start screen, then press it
   again when ready. After a failed report, green starts a new mission. Hold
   both receiver screen buttons for two seconds to reset a session by hand.

## Modules and checks

- `game.py` applies the puzzle rules and emits feedback events.
- `inputs.py` debounces buttons and cable changes. `pi.py` reads the physical
  devices and sends frames to the display.
- `screen.py` renders the small receiver view. `radio_screen.py` draws the
  HDMI view and `console.py` presents it. `audio.py` mixes and plays the radio dialogue, static,
  and feedback cues. `run.py` owns the app loop and cleanup.

Run `python -m unittest -v` in this directory with Pillow installed. The tests
exercise the full session, both waveform locks, clue display, all 24 complete
patch permutations, both report endings, timeout, manual and automatic resets,
and wheel wraparound. On the Pi, run a round with the physical controls and
check both report choices, the spoken endings, and the timer. If a microphone
is connected, test both voice reports and try an unclear report.
