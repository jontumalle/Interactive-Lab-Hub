"""Stage rules. Inputs and feedback are independent of the Pi drivers."""
from dataclasses import dataclass
from enum import Enum, auto


class Stage(Enum):
    HOME = auto()
    CALIBRATE = auto()
    BRIEFING = auto()
    SIGNAL = auto()
    RECORD = auto()
    DECODER = auto()
    PATCH = auto()
    TALK = auto()
    COMPLETE = auto()


RECORDS = (
    ("Triangle produced an", "odd-numbered code."),
    ("Moon produced a code", "greater than 3 and less than 6."),
)
DISPATCHES = {
    "dispatch-a": ("A", (("Voice", ("Triangle",)), ("Beacon", ("Cross",)))),
    "dispatch-b": ("B", (("Sensor", ("Hexagon",)), ("Distress", ("Cross", "Moon")))),
}
TARGETS = ((3.0, 0.60), (5.0, 0.35))
EMPTY_PANEL = ((),) * 8
SOLUTION = ((5,), (6,), (7,), (4,), (3,), (0,), (1,), (2,))
ENDINGS = {
    "cancel": ("MISSION CANCELED", "Deployment halted.", "Vale's intercept received."),
    "proceed": ("MISSION CONTINUED", "Team missed their check-in.", "Contact lost."),
}
REPORTS = {"cancel the mission": "cancel", "proceed with the mission": "proceed"}


@dataclass(frozen=True)
class Input:
    now: float
    position: int = 0
    x: float = 0
    y: float = 0
    pressed: str | None = None
    panel: tuple = EMPTY_PANEL
    panel_stable: bool = True
    reset_progress: float | None = None


def valid_pairs(panel):
    return all(
        len(peers) <= 1 and all(
            (source < 4) != (target < 4) and panel[target] == (source,)
            for target in peers
        )
        for source, peers in enumerate(panel)
    )


class Game:
    def __init__(self, voice_enabled=False, *, wheel_turn=0, wheel_home=0):
        self.voice_enabled = voice_enabled
        self.stage = Stage.BRIEFING if wheel_turn else Stage.HOME
        self.signal = 0
        self.frequency = 1.5
        self.amplitude = 0.25
        self.match_since = None
        self.last_tick = None
        self.home = wheel_home
        self.turn = wheel_turn
        self.calibration_start = 0
        self.briefing_done = False
        self.clue = None
        self.panel = EMPTY_PANEL
        self.status = ""
        self.talking = False
        self.ending = None

    def feedback(self, sound, message=""):
        self.status = message
        return sound

    def step(self, sample):
        dt = 0 if self.last_tick is None else min(0.1, sample.now - self.last_tick)
        self.last_tick = sample.now
        if sample.pressed:
            return self.press(sample)

        if self.stage == Stage.SIGNAL:
            return self.tune(sample, dt)

        if self.stage == Stage.PATCH and sample.panel_stable and sample.panel != self.panel:
            previous = self.panel
            self.panel = sample.panel
            if not valid_pairs(self.panel):
                return self.feedback("failure", "Check cable connections")
            removed = any(set(old) - set(new) for old, new in zip(previous, self.panel))
            return self.feedback("unplug" if removed else "plug")

    def press(self, sample):
        control = sample.pressed
        if control == "reset":
            if self.stage == Stage.BRIEFING:
                self.stage = Stage.HOME
                return self.feedback("recalibrate")
            self.__init__(self.voice_enabled, wheel_turn=self.turn, wheel_home=self.home)
            return self.feedback("restart" if self.turn else "reset")

        if self.stage in (Stage.BRIEFING, Stage.RECORD):
            return None

        if control == "green-release":
            if self.stage == Stage.TALK and self.talking:
                self.talking = False
                return self.feedback("read-report")
            return None

        if control == "green":
            if self.stage == Stage.TALK:
                if not self.voice_enabled:
                    return self.feedback("failure", "Use a screen button to report")
                self.talking = True
                return self.feedback("mic")
            if self.stage == Stage.COMPLETE:
                return self.feedback("failure", "Transmission already sent")
            if self.stage != Stage.PATCH:
                return self.feedback("failure", "Transmission unavailable")
            if not sample.panel_stable:
                return self.feedback("failure", "Cables settling. Try again")
            self.panel = sample.panel
            if not valid_pairs(self.panel):
                return self.feedback("failure", "Check cable connections")
            if any(not peers for peers in self.panel):
                return self.feedback("failure", "Connect all four sources")
            if self.panel != SOLUTION:
                return self.feedback("failure", "Routing rejected. Try again")
            self.stage = Stage.TALK
            self.clue = None
            return self.feedback("contact")

        if control in ("prev", "next"):
            if self.stage == Stage.TALK:
                if self.talking:
                    return None
                return self.submit_report("cancel" if control == "prev" else "proceed")
            return self.browse(control)

        if self.stage == Stage.TALK:
            return self.feedback("failure", "Use the Transmit button")

        if self.stage == Stage.HOME:
            self.calibration_start = sample.position
            self.stage = Stage.CALIBRATE
            return self.feedback("advance")

        if self.stage == Stage.CALIBRATE:
            turn = sample.position - self.calibration_start
            if abs(turn) < 8:
                return self.feedback("failure", "Make one full clockwise turn")
            self.turn = turn
            self.home = sample.position
            self.stage = Stage.BRIEFING
            self.briefing_done = False
            return self.feedback("calibrated")

        if self.stage == Stage.DECODER:
            offset = ((sample.position - self.home) / self.turn) % 1
            if abs(offset - 0.25) > 0.045:
                return self.feedback("failure", "Alignment rejected. Try again")
            self.stage = Stage.PATCH
            self.clue = "dispatch-a"
            self.panel = sample.panel if sample.panel_stable else EMPTY_PANEL
            return self.feedback("unlock", "Dispatch unlocked")

        return self.feedback("failure", "Wheel press unavailable")

    def submit_report(self, report):
        if self.stage != Stage.TALK:
            return None
        if report not in ENDINGS:
            return self.feedback("report-unclear", "Try again or use a screen button")
        self.ending = report
        self.stage = Stage.COMPLETE
        return self.feedback("complete" if report == "cancel" else "report-proceed")

    def audio_finished(self, clip, *, reset_held=False):
        if self.stage == Stage.BRIEFING:
            self.briefing_done |= clip == "briefing"
            if self.briefing_done and not reset_held:
                self.stage = Stage.SIGNAL
        elif self.stage == Stage.RECORD and clip == "chatter":
            self.stage = Stage.SIGNAL
            self.signal = 1
            self.clue = None
            self.frequency, self.amplitude = 2.0, 0.65

    def browse(self, control):
        if self.stage not in (Stage.DECODER, Stage.PATCH):
            return self.feedback("failure", "No other clue available")
        pages = (None, 0, 1)
        if self.stage == Stage.PATCH:
            pages = (*DISPATCHES, *pages)
        step = 1 if control == "next" else -1
        self.clue = pages[(pages.index(self.clue) + step) % len(pages)]
        return self.feedback("page")

    def tune(self, sample, dt):
        x = sample.x if abs(sample.x) > 0.16 else 0
        y = sample.y if abs(sample.y) > 0.16 else 0
        self.frequency = min(7.0, max(1.0, self.frequency + x * dt * 2.4))
        self.amplitude = min(0.85, max(0.15, self.amplitude + y * dt * 0.45))
        frequency, amplitude = TARGETS[self.signal]
        matched = abs(frequency - self.frequency) <= 0.18 and abs(amplitude - self.amplitude) <= 0.055
        if x or y or not matched:
            self.match_since = None
        elif self.match_since is None:
            self.match_since = sample.now
        elif sample.now - self.match_since >= 1:
            self.match_since = None
            if self.signal == 0:
                self.clue = 0
                self.stage = Stage.RECORD
                return self.feedback("lock")
            self.clue = None
            self.stage = Stage.DECODER
            return self.feedback("line-open")
