# The Last Transmission on the Pi

This app runs one session from waveform recovery to the final transmission. Keep
[pages 4, 5, and 7 of the player printables](../output/pdf/last-transmission-player-templates.pdf)
at the station. Cut the two encrypted dispatch cards from page 4 and keep them
with the facilitator. Place page 5 by the wheel and page 7 by the labeled sockets.
Hand out both dispatch cards when the screen reports that the decoder has unlocked them.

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
- Use `--swap-screen` if the screen buttons run in reverse order, or
  `--invert-x` / `--invert-y` if the stick axes run backward.

## Operator and player flow

1. Leave the leads plugged straight across or unplug them. Align Triangle to 1
   and press the dial. Turn the
   wheel exactly one full clockwise revolution, stop at the same alignment,
   and press again. This measures counts per turn and their direction. The
   operator verifies the visual alignment and full revolution.
2. Tune both waves with the joystick. Release the stick on a match to lock it.
   The right screen button moves from the first record to the second signal.
   After the second match, the screen buttons cycle through the two recovered
   records and the current stage screen.
3. Turn the decoder to the setting that satisfies both records, then press the
   wheel. The click submits the setting. A successful match unlocks the
   dispatch handoff. Leave the wheel at the confirmed setting to decode the cards.
4. Connect the four sources, then press the green button. The app evaluates the
   cable map after it has settled. Completion plays a success cue and the spoken
   final message. Hold both screen buttons for two seconds to reset the session.
   Put the leads back in their starting positions and home the wheel before
   passing it to the next player.

Distinct cues mark setup, new records, clue navigation, decoder unlock, cable
changes, and completion. Invalid or premature actions, rejected alignments,
unstable wiring at submission, invalid wiring, and rejected routes share a
failure sound and have on-screen feedback. Waveform tuning is continuous;
players get the lock cue when a centered match holds for one second.

## Modules and checks

- `game.py` applies the puzzle rules and emits feedback events.
- `inputs.py` debounces buttons and cable changes. `pi.py` reads the physical
  devices and sends frames to the display.
- `screen.py` renders the current stage or clue. `audio.py` produces and plays
  the cues and the spoken message. `run.py` owns the app loop and cleanup.

Run `python -m unittest -v` in this directory with Pillow installed. The tests
exercise the full session, all 24 complete patch permutations, rejected
actions, wheel wraparound, and reset input. For the on-Pi bench check, verify
each control independently, verify the wheel alignment survives a press, then
run a session through to spoken completion and reset.
