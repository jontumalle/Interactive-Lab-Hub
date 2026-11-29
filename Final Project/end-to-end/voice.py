"""Record push-to-talk input and recognize the two report commands locally."""

from pathlib import Path
import shutil
import signal
import subprocess
import wave

from game import REPORTS

RATE = 16000


class VoiceReport:
    def __init__(self, directory, device):
        for command in ("arecord", "pocketsphinx_continuous"):
            if not shutil.which(command):
                raise RuntimeError(f"Install {command} for voice reports")
        self.device = device
        self.raw = Path(directory) / "report.pcm"
        self.wav = Path(directory) / "report.wav"
        self.keywords = Path(directory) / "report.kws"
        self.keywords.write_text("".join(f"{phrase} /1e-20/\n" for phrase in REPORTS))
        self.recording = None

    def start(self):
        self.close()
        self.recording = subprocess.Popen([
            "arecord", "-q", "-D", self.device, "-t", "raw", "-f", "S16_LE",
            "-r", str(RATE), "-c", "1", "-d", "15", str(self.raw),
        ])

    def stop(self):
        if self.recording is None:
            return
        if self.recording.poll() is None:
            self.recording.send_signal(signal.SIGINT)
            try:
                self.recording.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.recording.kill()
                self.recording.wait()
        self.recording = None

    def finish(self):
        self.stop()
        try:
            samples = self.raw.read_bytes() if self.raw.exists() else b""
            if len(samples) < RATE // 2:
                return None
            return self.recognize(samples)
        finally:
            self.close()

    def recognize(self, samples):
        with wave.open(str(self.wav), "wb") as clip:
            clip.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            # Let the recognizer settle before speech and flush its final hypothesis.
            clip.writeframes(bytes(RATE) + samples + bytes(RATE * 3 // 2))
        result = subprocess.run([
            "pocketsphinx_continuous", "-infile", str(self.wav),
            "-kws", str(self.keywords), "-logfn", "/dev/null",
        ], capture_output=True, text=True, timeout=4, check=True)
        matches = {report for phrase, report in REPORTS.items() if phrase in result.stdout}
        return matches.pop() if len(matches) == 1 else None

    def close(self):
        self.stop()
        self.raw.unlink(missing_ok=True)
        self.wav.unlink(missing_ok=True)
