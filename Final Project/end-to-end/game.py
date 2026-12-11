"""Stage rules. Inputs and feedback are independent of the Pi drivers."""
from dataclasses import dataclass
from enum import Enum, auto
from math import ceil


class Stage(Enum):
    HOME = auto()
    CALIBRATE = auto()
    READY = auto()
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
WAVELENGTH_TOLERANCE = 0.25  # Measured in cycles across the receiver display.
DECODER_TOLERANCE = 0.045
CONFIRMED_SETTING = "Triangle at 3 / Moon at 4"
SESSION_SECONDS = 8 * 60
SUCCESS_RESET_SECONDS = 30
START_PROMPT = "Press the green button to start"
RESTART_PROMPT = "Press the green button to restart"
TIMEOUT_PROMPT = "Press the green Transmit button to reset"
EMPTY_PANEL = ((),) * 8
SOLUTION = ((5,), (6,), (7,), (4,), (3,), (0,), (1,), (2,))
ENDINGS = {
    "cancel": ("MISSION CANCELED", "Deployment halted.", "Vale's intercept received."),
    "proceed": ("MISSION FAILED", "Team missed their check-in.", "Contact lost."),
    "timeout": ("TIME EXPIRED", "The team reached the rendezvous.", "Contact lost."),
}
REPORTS = {"cancel the mission": "cancel", "proceed with the mission": "proceed"}


@dataclass(frozen=True)
class Input:
    now: float
    position: int = 0
    x: float = 0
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
    def __init__(self, voice_enabled=False, *, wheel_turn=0, wheel_home=0,
                 browse_clues=False, session_seconds=SESSION_SECONDS,
                 success_reset_seconds=SUCCESS_RESET_SECONDS):
        self.voice_enabled = voice_enabled
        self.browse_clues = browse_clues
        self.session_seconds = session_seconds
        self.success_reset_seconds = success_reset_seconds
        self.home = wheel_home
        self.turn = wheel_turn
        self.reset_session()

    def reset_session(self):
        self.stage = Stage.READY if self.turn else Stage.HOME
        self.signal = 0
        self.frequency = 1.5
        self.last_tick = None
        self.deadline = None
        self.restart_at = None
        self.calibration_start = 0
        self.briefing_done = False
        self.clue = None
        self.decoder_moved = False
        self.panel = EMPTY_PANEL
        self.status = ""
        self.talking = False
        self.ending = None

    @property
    def seconds_left(self):
        deadline = self.restart_at if self.stage == Stage.COMPLETE else self.deadline
        if deadline is None:
            return None
        return max(0, ceil(deadline - self.last_tick))

    @property
    def clock(self):
        seconds = self.seconds_left
        if seconds is None:
            return ""
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def decoder_aligned(self, position):
        counts_per_turn = abs(self.turn)
        clockwise = position - self.home if self.turn > 0 else self.home - position
        offset = clockwise % counts_per_turn
        target = counts_per_turn / 4
        near_angle = abs(offset - target) <= DECODER_TOLERANCE * counts_per_turn
        # One count of leeway covers press movement without accepting an adjacent
        # wheel mark when the encoder reports at least two counts per mark.
        click_tolerance = 1 if counts_per_turn >= 16 else 0
        near_click = abs(offset - round(target)) <= click_tolerance
        return near_angle or near_click

    def feedback(self, sound, message=""):
        self.status = message
        return sound

    def step(self, sample):
        dt = 0 if self.last_tick is None else min(0.1, sample.now - self.last_tick)
        self.last_tick = sample.now
        if sample.pressed == "reset":
            if self.stage == Stage.READY:
                self.stage = Stage.HOME
                return self.feedback("recalibrate")
            self.reset_session()
            return self.feedback("reset")

        if self.stage == Stage.COMPLETE:
            if sample.pressed == "green":
                timed_out = self.ending == "timeout"
                self.reset_session()
                if timed_out:
                    return self.feedback("standby")
                return self.press(sample)
            if self.restart_at is not None and sample.now >= self.restart_at:
                self.reset_session()
                return self.feedback("standby")
            return None

        if self.deadline is not None and sample.now >= self.deadline:
            return self.finish("timeout", "report-timeout")

        if self.stage == Stage.PATCH:
            self.decoder_moved = not self.decoder_aligned(sample.position)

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
        if self.stage == Stage.READY:
            if control == "green":
                self.stage = Stage.BRIEFING
                self.last_tick = sample.now
                self.deadline = sample.now + self.session_seconds
                return self.feedback("start")
            return None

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
            return self.browse(control) if self.browse_clues else None

        if self.stage == Stage.TALK:
            return self.feedback("failure", "Use the Transmit button")

        if control != "wheel":
            return None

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
            self.stage = Stage.READY
            return self.feedback("calibrated")

        if self.stage == Stage.DECODER:
            if not self.decoder_aligned(sample.position):
                return self.feedback("failure", "Alignment rejected. Try again")
            self.stage = Stage.PATCH
            self.clue = "dispatch-a" if self.browse_clues else None
            self.panel = sample.panel if sample.panel_stable else EMPTY_PANEL
            return self.feedback("unlock")

        return self.feedback("failure", "Wheel press unavailable")

    def submit_report(self, report):
        if self.stage != Stage.TALK:
            return None
        if report not in REPORTS.values():
            return self.feedback("report-unclear", "Try again or use a screen button")
        return self.finish(report, "complete" if report == "cancel" else "report-proceed")

    def finish(self, ending, event):
        self.ending = ending
        self.stage = Stage.COMPLETE
        self.deadline = None
        self.talking = False
        return self.feedback(event)

    def audio_finished(self, clip, *, reset_held=False):
        if self.stage == Stage.BRIEFING:
            self.briefing_done |= clip == "briefing"
            if self.briefing_done and not reset_held:
                self.stage = Stage.SIGNAL
        elif self.stage == Stage.RECORD and clip == "chatter":
            self.stage = Stage.SIGNAL
            self.signal = 1
            self.clue = None
            self.frequency = 2.0
        elif self.ending == "cancel" and clip == "success-ended":
            self.restart_at = self.last_tick + self.success_reset_seconds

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
        self.frequency = min(7.0, max(1.0, self.frequency + x * dt * 2.4))
        frequency, _ = TARGETS[self.signal]
        if abs(frequency - self.frequency) > WAVELENGTH_TOLERANCE:
            return None
        if self.signal == 0:
            self.clue = 0
            self.stage = Stage.RECORD
            return self.feedback("lock")
        self.clue = None
        self.stage = Stage.DECODER
        return self.feedback("line-open")
