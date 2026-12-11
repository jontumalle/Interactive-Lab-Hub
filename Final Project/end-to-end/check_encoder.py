"""Measure decoder wheel repeatability without changing game calibration."""
import argparse
from contextlib import ExitStack
from dataclasses import dataclass, field
import fcntl
import signal
from time import monotonic, sleep

from PIL import Image, ImageDraw

from inputs import Stable
from radio_screen import ACCENT, AMBER, BG, BORDER, DIM, INK, SIZE, mono
from screen import font

LAPS = 6


@dataclass
class Check:
    anchor: int | None = None
    reference: int | None = None
    trials: list = field(default_factory=list)
    message: str = ""

    @property
    def prompt(self):
        if self.message:
            return self.message
        if self.anchor is None:
            return "Align Triangle to 1, then press the dial."
        if self.reference is None:
            return "Turn once clockwise. Align Triangle to 1 and press."
        if len(self.trials) == LAPS:
            return "Test complete. Press the dial to start over."
        return "Turn once either way. Align Triangle to 1 and press."

    def record(self, before, after, peak):
        self.message = ""
        if self.anchor is None or len(self.trials) == LAPS:
            self.anchor, self.reference = after, None
            self.trials.clear()
            return f"Home recorded. Push movement {peak} counts."

        delta = before - self.anchor
        self.anchor = after
        if abs(delta) < 8:
            self.message = f"Only {abs(delta)} counts. Try a full turn. Push moved {peak}."
            return self.message
        if self.reference is None:
            self.reference = delta
            return f"Clockwise reference {delta:+d} counts. Push movement {peak} counts."

        direction = 1 if delta * self.reference > 0 else -1
        error = abs(delta) - abs(self.reference)
        degrees = 360 * error / abs(self.reference)
        self.trials.append((direction, delta, error, degrees, peak))
        side = "CW" if direction == 1 else "CCW"
        return (f"Lap {len(self.trials)} {side}  {delta:+d} counts  "
                f"error {error:+d} ({degrees:+.1f}°)  push movement {peak} counts")


class Press:
    def __init__(self):
        self.button = Stable(0.035)
        self.last = None
        self.before = None
        self.peak = 0
        self.armed = False

    def read(self, position, held, now):
        stable = self.button.update(held, now)
        result = None
        if self.armed and held and self.before is None:
            self.before = self.last if self.last is not None else position
            self.peak = 0
        if self.before is not None:
            self.peak = max(self.peak, abs(position - self.before))
        if stable is True and held and self.before is not None:
            self.armed = False
        if stable is False and not held:
            if self.before is not None and not self.armed:
                result = self.before, position, self.peak
            self.armed = True
            self.before = None
        self.last = position
        return result


def render(check, position):
    image = Image.new("RGB", SIZE, BG)
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size=21, color=INK, fixed=False):
        draw.text((x, y), value, fill=color, font=mono(size) if fixed else font(size))

    text(24, 19, "DECODER WHEEL  /  REPEATABILITY", 22, ACCENT, True)
    text(645, 21, f"ENCODER {position:+d}", 18, DIM, True)
    draw.line((24, 57, 856, 57), fill=BORDER, width=2)
    text(24, 70, check.prompt, 25, AMBER if check.message else INK)
    reference = "—" if check.reference is None else f"{check.reference:+d} counts / turn"
    text(24, 117, f"Reference   {reference}", 22, ACCENT, True)

    columns = (24, 122, 260, 420, 585)
    for x, title in zip(columns, ("LAP", "DIRECTION", "COUNTS", "ERROR", "PUSH MOVEMENT")):
        text(x, 172, title, 17, DIM, True)
    for i, (direction, delta, error, degrees, peak) in enumerate(check.trials, start=1):
        y = 201 + (i - 1) * 32
        draw.line((24, y - 3, 856, y - 3), fill=BORDER)
        values = (str(i), "CW" if direction == 1 else "CCW", f"{delta:+d}",
                  f"{error:+d} / {degrees:+.1f}°", f"{peak} counts")
        for x, value in zip(columns, values):
            text(x, y, value, 19, INK, True)
    if check.trials:
        worst_turn = max(abs(lap[3]) for lap in check.trials)
        worst_push = max(lap[4] for lap in check.trials)
        counts = [abs(lap[1]) for lap in check.trials]
        text(24, 411, f"Range {min(counts)}–{max(counts)} counts   Worst error {worst_turn:.1f}°"
             f"   Max push {worst_push}", 19, ACCENT, True)
    text(24, 459, "Escape exits", 17, DIM)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--encoder-address", type=lambda value: int(value, 0), default=0x36)
    parser.add_argument("--terminal", action="store_true", help="print measurements without opening HDMI")
    args = parser.parse_args()

    from pi import DecoderWheel

    stopped = False

    def stop(*_):
        nonlocal stopped
        stopped = True

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    with ExitStack() as stack:
        lock = stack.enter_context(open("/tmp/last-transmission.lock", "a"))
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.exit(1, "Last Transmission or the encoder test is already running.\n")
        wheel = DecoderWheel(args.encoder_address)
        console = None
        if not args.terminal:
            from console import Console

            console = Console(stack)
        check = Check()
        press = Press()
        last = None
        print(f"Encoder connected at {args.encoder_address:#04x}. {check.prompt}", flush=True)
        while not stopped and (console is None or not console.closed):
            position, held = wheel.position, wheel.pressed
            result = press.read(position, held, monotonic())
            if result is not None:
                print(check.record(*result), flush=True)
                print(check.prompt, flush=True)
            if console is not None:
                key = position, len(check.trials), check.prompt
                if key != last:
                    console.set_image(render(check, position))
                    last = key
                console.window.update()
            sleep(0.018)


if __name__ == "__main__":
    main()
