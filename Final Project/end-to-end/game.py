"""Stage rules. Inputs and feedback are independent of the Pi drivers."""
from dataclasses import dataclass
from enum import Enum, auto


class Stage(Enum):
    HOME = auto()
    CALIBRATE = auto()
    SIGNAL = auto()
    RECORD = auto()
    DECODER = auto()
    PATCH = auto()
    COMPLETE = auto()


RECORDS = (
    ("Triangle produced an", "odd-numbered code."),
    ("Moon produced a code", "greater than 3 and less than 6."),
)
TARGETS = ((3.0, 0.60), (5.0, 0.35))
EMPTY_PANEL = ((),) * 8
SOLUTION = ((5,), (6,), (7,), (4,), (3,), (0,), (1,), (2,))
FINAL_MESSAGE = ("The archive is secure.", "Delivery confirmed.")


@dataclass(frozen=True)
class Input:
    now: float
    position: int = 0
    x: float = 0
    y: float = 0
    pressed: str | None = None
    panel: tuple = EMPTY_PANEL
    panel_stable: bool = True


def valid_pairs(panel):
    return all(
        len(peers) <= 1 and all(
            (source < 4) != (target < 4) and panel[target] == (source,)
            for target in peers
        )
        for source, peers in enumerate(panel)
    )


class Game:
    def __init__(self):
        self.stage = Stage.HOME
        self.signal = 0
        self.frequency = 1.5
        self.amplitude = 0.25
        self.match_since = None
        self.last_tick = None
        self.home = 0
        self.turn = 0
        self.clue = None
        self.panel = EMPTY_PANEL
        self.status = ""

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
            self.__init__()
            return self.feedback("advance")

        if control == "green":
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
            self.stage = Stage.COMPLETE
            self.clue = None
            return self.feedback("complete")

        if control in ("prev", "next"):
            return self.browse(control)

        if self.stage == Stage.HOME:
            self.home = sample.position
            self.stage = Stage.CALIBRATE
            return self.feedback("advance")

        if self.stage == Stage.CALIBRATE:
            turn = sample.position - self.home
            if abs(turn) < 8:
                return self.feedback("failure", "Make one full clockwise turn")
            self.turn = turn
            self.home = sample.position
            self.stage = Stage.SIGNAL
            return self.feedback("advance")

        if self.stage == Stage.DECODER:
            offset = ((sample.position - self.home) / self.turn) % 1
            if abs(offset - 0.25) > 0.045:
                return self.feedback("failure", "Alignment rejected. Try again")
            self.stage = Stage.PATCH
            self.clue = None
            self.panel = sample.panel if sample.panel_stable else EMPTY_PANEL
            return self.feedback("unlock", "Dispatch unlocked")

        return self.feedback("failure", "Wheel press unavailable")

    def browse(self, control):
        if self.stage == Stage.RECORD and control == "next":
            self.stage = Stage.SIGNAL
            self.signal = 1
            self.clue = None
            self.frequency, self.amplitude = 2.0, 0.65
            return self.feedback("advance")
        if self.stage in (Stage.DECODER, Stage.PATCH):
            pages = (None, 0, 1)
            step = 1 if control == "next" else -1
            self.clue = pages[(pages.index(self.clue) + step) % len(pages)]
            return self.feedback("page")
        return self.feedback("failure", "No other clue available")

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
            self.clue = self.signal
            self.stage = Stage.RECORD if self.signal == 0 else Stage.DECODER
            return self.feedback("lock")
