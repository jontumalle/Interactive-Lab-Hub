"""Generate short feedback cues and serialize playback on the Pi speaker."""
from array import array
from collections import deque
import json
from math import sin, sqrt, tanh, tau
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import wave

CUES = {
    "advance": (440, 660),
    "page": (570,),
    "lock": (523, 659, 784),
    "unlock": (440, 554, 659, 880),
    "plug": (710,),
    "unplug": (345,),
    "failure": (250, 180),
    "complete": (523, 659, 784, 1047),
    "mic": (680,),
}

HERE = Path(__file__).resolve().parent
DIALOGUE = json.loads((HERE / "radio-script.json").read_text(encoding="utf-8"))
MIX = {
    "briefing": ("slt", 0, 0, -13),
    "chatter": ("awb", 0.60, 570, -18),
    "ellis": ("rms", 0.35, 115, -16),
}

SEQUENCES = {
    "briefing": ("briefing",),
    "lock": ("lock", "chatter"),
    "line-open": ("lock", "ellis-line"),
    "contact": ("ellis-ready",),
    "report-proceed": ("ellis-proceed",),
    "report-unclear": ("ellis-unclear",),
    "complete": ("ellis-reply", "complete"),
    "reset": ("advance",),
}


def write_samples(path, rate, samples):
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        output.writeframes(samples.tobytes())


def write_tone(path, frequencies):
    rate = 22050
    length = int(rate * 0.105)
    samples = array("h")
    for frequency in frequencies:
        samples.extend(
            int(10000 * min(1, i / 180, (length - i) / 420) * sin(tau * frequency * i / rate))
            for i in range(length)
        )
        samples.extend([0] * int(rate * 0.035))
    write_samples(path, rate, samples)


def write_dialogue(path, name, words):
    voice, filter_strength, noise, target_db = MIX.get(name, MIX["ellis"])
    source = HERE / "radio-audio" / f"{name}.wav"
    if not source.is_file():
        if shutil.which("flite"):
            command = ["flite", "-voice", voice, "-t", words, "-o", str(path)]
        elif shutil.which("espeak-ng"):
            command = ["espeak-ng", "-s", "165", "-w", str(path), words]
        else:
            raise RuntimeError(f"Missing radio clip {name}. Install flite or espeak-ng for playback.")
        subprocess.run(command, check=True)
        source = path
    with wave.open(str(source), "rb") as recording:
        if recording.getnchannels() != 1 or recording.getsampwidth() != 2:
            raise ValueError(f"{source.name} must be a mono 16-bit PCM WAV")
        rate = recording.getframerate()
        samples = array("h", recording.readframes(recording.getnframes()))
    if sys.byteorder != "little":
        samples.byteswap()
    if not samples:
        raise ValueError(f"{source.name} is empty")

    filtered = []
    previous = 0
    for sample in samples:
        filtered.append(sample - filter_strength * previous)
        previous = sample
    rms = sqrt(sum(sample * sample for sample in filtered) / len(samples))
    if not rms:
        raise ValueError(f"{source.name} is silent")
    gain = min(4, 32768 * 10 ** (target_db / 20) / rms)
    random = Random(19)
    mixed = array("h", [0]) * (rate // 4 if noise else 0)
    for sample in filtered:
        boosted = sample * gain + random.randint(-noise, noise)
        # Keep ordinary speech linear and compress peaks above the knee.
        if abs(boosted) > 18000:
            peak = 18000 + 12000 * tanh((abs(boosted) - 18000) / 12000)
            boosted = peak if boosted > 0 else -peak
        mixed.append(int(boosted))
    write_samples(path, rate, mixed)


class Audio:
    def __init__(self, directory, device):
        if not shutil.which("aplay"):
            raise RuntimeError("Install aplay for audio feedback")
        self.command = ["aplay", "-q", "-D", device]
        self.paths = {name: Path(directory) / f"{name}.wav" for name in CUES}
        for name, frequencies in CUES.items():
            write_tone(self.paths[name], frequencies)
        for name, clip in DIALOGUE.items():
            self.paths[name] = Path(directory) / f"{name}.wav"
            write_dialogue(self.paths[name], name, clip["text"])
        for name, volume in (("static", 2200), ("faint-static", 850)):
            self.paths[name] = Path(directory) / f"{name}.wav"
            random = Random(31)
            write_samples(self.paths[name], 22050, array("h", (
                random.randint(-volume, volume) for _ in range(11025)
            )))
        self.pending = deque()
        self.process = None
        self.playing = None

    def play_now(self, name):
        subprocess.run(self.command + [str(self.paths[name])], timeout=3, check=True)

    def cue(self, name, ambient=None):
        if name == "reset":
            self.interrupt()
        for clip in SEQUENCES.get(name, (name,) if name else ()):
            if clip not in self.pending and clip != self.playing:
                self.pending.append(clip)
        self.update(ambient)

    def update(self, ambient):
        if self.process is not None:
            result = self.process.poll()
            if result is None:
                return
            self.process = None
            self.playing = None
            if result:
                raise RuntimeError(f"Speaker playback failed (aplay exit {result})")
        name = self.pending.popleft() if self.pending else ambient
        if name:
            self.playing = name
            self.process = subprocess.Popen(self.command + [str(self.paths[name])])

    def close(self):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            self.process.wait()
        self.process = None
        self.playing = None

    def interrupt(self):
        self.close()
        self.pending.clear()
