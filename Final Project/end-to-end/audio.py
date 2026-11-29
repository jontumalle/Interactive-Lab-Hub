"""Generate short feedback cues and serialize playback on the Pi speaker."""
from array import array
from collections import deque
from math import sin, tau
from pathlib import Path
import shutil
import subprocess
import sys
import wave

from game import FINAL_MESSAGE

CUES = {
    "advance": (440, 660),
    "page": (570,),
    "lock": (523, 659, 784),
    "unlock": (440, 554, 659, 880),
    "plug": (710,),
    "unplug": (345,),
    "failure": (250, 180),
    "complete": (523, 659, 784, 1047),
}


def write_tone(path, frequencies):
    rate = 22050
    length = int(rate * 0.105)
    samples = array("h")
    for frequency in frequencies:
        samples.extend(
            int(8000 * min(1, i / 180, (length - i) / 420) * sin(tau * frequency * i / rate))
            for i in range(length)
        )
        samples.extend([0] * int(rate * 0.035))
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        output.writeframes(samples.tobytes())


class Audio:
    def __init__(self, directory, device):
        for command in ("aplay", "espeak-ng"):
            if not shutil.which(command):
                raise RuntimeError(f"Install {command} for audio feedback")
        self.command = ["aplay", "-q", "-D", device]
        self.paths = {name: Path(directory) / f"{name}.wav" for name in CUES}
        for name, frequencies in CUES.items():
            write_tone(self.paths[name], frequencies)
        self.paths["message"] = Path(directory) / "message.wav"
        subprocess.run(
            ["espeak-ng", "-w", str(self.paths["message"]), " ".join(FINAL_MESSAGE)],
            check=True,
        )
        self.pending = deque()
        self.process = None

    def play_now(self, name):
        subprocess.run(self.command + [str(self.paths[name])], timeout=3, check=True)

    def cue(self, name):
        if name == "complete":
            self.pending.clear()
            self.pending.extend(("complete", "message"))
        elif name and name not in self.pending:
            self.pending.append(name)
        self.update()

    def update(self):
        if self.process is not None:
            result = self.process.poll()
            if result is None:
                return
            self.process = None
            if result:
                raise RuntimeError(f"Speaker playback failed (aplay exit {result})")
        if self.pending:
            name = self.pending.popleft()
            self.process = subprocess.Popen(self.command + [str(self.paths[name])])

    def close(self):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            self.process.wait()
