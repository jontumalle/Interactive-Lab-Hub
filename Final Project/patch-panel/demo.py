"""Standalone eight-socket demo for the Mini PiTFT and USB speakers."""
import argparse
from contextlib import ExitStack
import math
from pathlib import Path
import signal
import struct
import subprocess
import tempfile
import time
import wave

from PIL import Image, ImageDraw, ImageFont


NAMES = ('Voice', 'Beacon', 'Sensor', 'Distress', 'Port 1', 'Port 2', 'Port 3', 'Port 4')
GPIO = (6, 12, 13, 19, 20, 16, 26, 21)
SOLUTION = ((5,), (6,), (7,), (4,))
CLUES = ('Voice needs lowest delay', 'Beacon needs long range',
         'Sensor needs short range', 'Distress: long + encrypted')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


class Panel:
    def __init__(self, stack):
        import board
        import digitalio
        from adafruit_rgb_display import st7789
        self.io = digitalio
        self.pins = [stack.enter_context(digitalio.DigitalInOut(getattr(board, f'D{n}')))
                     for n in GPIO]
        self.release()
        backlight = stack.enter_context(digitalio.DigitalInOut(board.D22))
        cs = stack.enter_context(digitalio.DigitalInOut(board.D5))
        dc = stack.enter_context(digitalio.DigitalInOut(board.D25))
        backlight.switch_to_output(value=True)
        self.display = st7789.ST7789(
            board.SPI(), cs=cs, dc=dc, rst=None, baudrate=64000000,
            width=135, height=240, x_offset=53, y_offset=40, rotation=90)

    def release(self):
        for pin in self.pins:
            pin.switch_to_input(pull=self.io.Pull.UP)

    def scan(self):
        # Scan all eight nodes to detect same-side cables as well as valid pairs.
        # Only one output exists at any time, and it always drives low.
        result = []
        for index, pin in enumerate(self.pins):
            try:
                pin.switch_to_output(value=False)
                time.sleep(0.003)
                result.append(tuple(i for i, other in enumerate(self.pins)
                                    if i != index and not other.value))
            finally:
                pin.switch_to_input(pull=self.io.Pull.UP)
        return tuple(result)


def solved(mapping):
    expected = SOLUTION + ((3,), (0,), (1,), (2,))
    return mapping == expected


def invalid(mapping):
    return any(len(peers) > 1 or any((i < 4) == (j < 4) for j in peers)
               for i, peers in enumerate(mapping))


def frame(mapping, won, elapsed):
    image = Image.new('RGB', (240, 135), '#09151c')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(FONT, 12)
    small = ImageFont.truetype(FONT, 11)
    title = 'TRANSMISSION RECEIVED' if won else 'PATCH PANEL DEMO'
    draw.text((5, 2), title, font=font, fill='#67e5c0')
    if won:
        draw.text((5, 29), 'The archive is secure.', font=font, fill='white')
        draw.text((5, 48), 'Delivery confirmed.', font=font, fill='white')
        draw.text((5, 91), 'Unplug a cable to play again', font=small, fill='#9eafba')
        return image
    for i in range(4):
        peers = mapping[i]
        destination = ', '.join(NAMES[j] for j in peers) if peers else '--'
        draw.text((5, 22 + i * 17), f'{NAMES[i]:8} > {destination}',
                  font=small, fill='white')
    status = 'Check socket groups' if invalid(mapping) else 'Connect all four sources'
    draw.text((5, 92), status, font=small, fill='#ffc96b')
    draw.text((5, 116), CLUES[int(elapsed / 5) % 4], font=small, fill='#67e5c0')
    return image


class Audio:
    def __init__(self, directory, device):
        self.device = device
        self.process = None
        self.paths = {}
        for name, notes in [('connect', (660,)), ('disconnect', (330,)),
                            ('invalid', (220, 180)), ('success', (523, 659, 784, 1047))]:
            path = Path(directory) / f'{name}.wav'
            samples = bytearray()
            for frequency in notes:
                duration = 0.16
                count = int(22050 * duration)
                for i in range(count):
                    envelope = min(1, i / 220, (count - i) / 440)
                    value = int(6500 * envelope * math.sin(2 * math.pi * frequency * i / 22050))
                    samples.extend(struct.pack('<h', value))
            with wave.open(str(path), 'wb') as output:
                output.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
                output.writeframes(samples)
            self.paths[name] = path

    def play(self, name):
        self.close()
        self.process = subprocess.Popen(
            ['aplay', '-q', '-D', self.device, str(self.paths[name])])

    def close(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.process.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audio-device', default='plughw:CARD=UACDemoV10,DEV=0')
    parser.add_argument('--seconds', type=float, help='Stop after a timed hardware check')
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    with ExitStack() as stack:
        panel = Panel(stack)
        stack.callback(panel.release)
        directory = stack.enter_context(tempfile.TemporaryDirectory(prefix='patch-audio-'))
        audio = Audio(directory, args.audio_device)
        stack.callback(audio.close)
        stable = tuple(() for _ in GPIO)
        candidate = None
        changed_at = start = time.monotonic()
        audio.play('connect')
        print('Patch demo running. Ctrl+C stops. Solution: Voice-2 Beacon-3 Sensor-4 Distress-1.', flush=True)
        while args.seconds is None or time.monotonic() - start < args.seconds:
            now = time.monotonic()
            sample = panel.scan()
            if sample != candidate:
                candidate, changed_at = sample, now
            if sample != stable and now - changed_at >= 0.6:
                previous = stable
                stable = sample
                print(dict(zip(NAMES, [[NAMES[j] for j in peers] for peers in stable])), flush=True)
                event = 'disconnect' if sum(map(len, stable)) < sum(map(len, previous)) else 'connect'
                if invalid(stable):
                    event = 'invalid'
                if solved(stable):
                    event = 'success'
                audio.play(event)
            panel.display.image(frame(stable, solved(stable), now - start))
            time.sleep(0.08)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Patch demo stopped.', flush=True)
