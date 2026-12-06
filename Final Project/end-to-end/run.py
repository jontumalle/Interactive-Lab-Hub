"""Run one complete Last Transmission session on the Raspberry Pi."""
import argparse
from contextlib import ExitStack, suppress
import signal
from subprocess import SubprocessError
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from audio import Audio
from game import Game, Stage
from pi import PiDisplay, PiInputs
from screen import fault, render
from voice import VoiceReport


def stop(_signal, _frame):
    raise KeyboardInterrupt


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--green-address", type=lambda value: int(value, 0), default=0x6F)
    parser.add_argument("--encoder-address", type=lambda value: int(value, 0), default=0x36)
    parser.add_argument("--audio-device", default="default")
    parser.add_argument("--mic-device", help="ALSA capture device for spoken reports")
    parser.add_argument("--swap-screen", action="store_true")
    parser.add_argument("--invert-x", action="store_true")
    parser.add_argument("--invert-y", action="store_true")
    return parser.parse_args()


def main():
    args = arguments()
    signal.signal(signal.SIGTERM, stop)
    with ExitStack() as stack:
        speaker = display = None
        try:
            directory = stack.enter_context(TemporaryDirectory(prefix="last-transmission-"))
            speaker = Audio(directory, args.audio_device)
            stack.callback(speaker.close)
            voice = None
            if args.mic_device:
                voice = VoiceReport(directory, args.mic_device)
                stack.callback(voice.close)
            display = PiDisplay(stack)
            speaker.play_now("advance")
            game = Game(voice_enabled=voice is not None)
            display.show(render(game))
            controls = PiInputs(stack, args)
            last_frame = None
            print("Last Transmission ready. Follow the wheel setup on the Mini PiTFT.", flush=True)
            while True:
                event = game.step(controls.read(monotonic(), game.stage))
                if voice is not None:
                    try:
                        if event == "mic":
                            speaker.interrupt()
                            voice.start()
                        elif event == "read-report":
                            event = game.submit_report(voice.finish())
                        elif event == "reset":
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
                    game.audio_finished(speaker.cue(event, ambient))
                frame = render(game)
                pixels = frame.tobytes()
                if pixels != last_frame:
                    display.show(frame)
                    last_frame = pixels
                sleep(0.018)
        except KeyboardInterrupt:
            return 0
        except Exception as exc:
            print(f"Last Transmission stopped: {exc}", file=sys.stderr)
            if display is not None:
                with suppress(Exception):
                    display.show(fault())
            if speaker is not None:
                with suppress(Exception):
                    speaker.close()
                    speaker.play_now("failure")
            if display is not None and sys.stdin.isatty():
                print("Press Ctrl+C to exit the fault screen.", file=sys.stderr)
                with suppress(KeyboardInterrupt):
                    signal.pause()
            return 1


if __name__ == "__main__":
    sys.exit(main())
