"""Run one complete Last Transmission session on the Raspberry Pi."""
import argparse
from contextlib import ExitStack, suppress
import signal
from subprocess import SubprocessError
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from audio import Audio, DIALOGUE
from game import Game, Stage
from pi import PiDisplay, PiInputs
from screen import fault, render, render_pitft
from voice import VoiceReport
from wheel_calibration import calibration_path, load_turn, save_turn


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--green-address", type=lambda value: int(value, 0), default=0x6F)
    parser.add_argument("--encoder-address", type=lambda value: int(value, 0), default=0x36)
    parser.add_argument("--audio-device", default="default")
    parser.add_argument("--mic-device", help="ALSA capture device for spoken reports")
    parser.add_argument("--console", action="store_true",
                        help="show a fullscreen companion view on the Pi desktop")
    parser.add_argument("--swap-screen", action="store_true")
    parser.add_argument("--invert-x", action="store_true")
    parser.add_argument("--invert-y", action="store_true")
    return parser.parse_args()


def main():
    args = arguments()
    stopping = False

    def stop(_signal, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    with ExitStack() as stack:
        speaker = display = console = None
        try:
            directory = stack.enter_context(TemporaryDirectory(prefix="last-transmission-"))
            speaker = Audio(directory, args.audio_device)
            stack.callback(speaker.close)
            voice = None
            if args.mic_device:
                voice = VoiceReport(directory, args.mic_device)
                stack.callback(voice.close)
            display = PiDisplay(stack)
            if args.console:
                from console import Console

                console = Console(stack)
            path = calibration_path(args.encoder_address)
            try:
                wheel_turn = load_turn(path) or 0
            except (OSError, ValueError) as exc:
                print(f"Wheel calibration could not be read from {path}: {exc}", file=sys.stderr)
                wheel_turn = 0
            speaker.play_now("advance")
            game = Game(voice_enabled=voice is not None, wheel_turn=wheel_turn)
            frame = render_pitft(game) if console is not None else render(game)
            display.show(frame)
            last_frame = frame.tobytes()
            if console is not None:
                console.show(game)
            controls = PiInputs(stack, args)
            setup_screen = "HDMI display" if console is not None else "Mini PiTFT"
            if wheel_turn:
                print("Last Transmission ready. Loaded wheel calibration.", flush=True)
                speaker.cue("briefing")
            else:
                print(f"Last Transmission ready. Follow the wheel setup on the {setup_screen}.", flush=True)
            reset_until = 0
            while not stopping and (console is None or not console.closed):
                now = monotonic()
                sample = controls.read(now, game.stage)
                event = game.step(sample)
                if event in ("reset", "restart"):
                    reset_until = now + 1.5
                elif event == "calibrated":
                    try:
                        save_turn(path, game.turn, sample.position, controls.set_wheel_position)
                    except OSError as exc:
                        print(f"Wheel calibration could not be saved to {path}: {exc}", file=sys.stderr)
                        game.status = "Calibration active for this session only"
                    else:
                        game.home = 0
                if voice is not None:
                    try:
                        if event == "mic":
                            speaker.interrupt()
                            voice.start()
                        elif event == "read-report":
                            event = game.submit_report(voice.finish())
                        elif event in ("reset", "restart", "recalibrate"):
                            voice.close()
                    except (OSError, SubprocessError) as exc:
                        print(f"Voice report unavailable: {exc}", file=sys.stderr)
                        voice.close()
                        game.talking = False
                        event = game.submit_report(None)
                ambient = None
                if game.stage == Stage.SIGNAL:
                    ambient = "faint-static" if game.signal else "static"
                if not game.talking:
                    game.audio_finished(speaker.cue(event, ambient),
                                        reset_held=sample.reset_progress is not None)
                # Once the chord has fired, return to the calibration directions or
                # the reset acknowledgement instead of drawing the hold prompt again.
                progress = sample.reset_progress
                if progress == 1:
                    progress = None
                reset_complete = now < reset_until
                if console is not None or progress is not None or reset_complete:
                    frame = render_pitft(game, progress, reset_complete)
                else:
                    frame = render(game)
                pixels = frame.tobytes()
                if pixels != last_frame:
                    display.show(frame)
                    last_frame = pixels
                if console is not None:
                    console.show(game, game.talking or speaker.playing in DIALOGUE)
                sleep(0.018)
            return 0
        except Exception as exc:
            print(f"Last Transmission stopped: {exc}", file=sys.stderr)
            if display is not None:
                with suppress(Exception):
                    display.show(fault())
            if console is not None:
                with suppress(Exception):
                    console.show_fault()
            if speaker is not None:
                with suppress(Exception):
                    speaker.close()
                    speaker.play_now("failure")
            if display is not None and sys.stdin.isatty():
                print("Press Ctrl+C to exit the fault screen.", file=sys.stderr)
                while not stopping and (console is None or not console.closed):
                    if console is not None:
                        console.window.update()
                    sleep(0.1)
            return 1


if __name__ == "__main__":
    sys.exit(main())
