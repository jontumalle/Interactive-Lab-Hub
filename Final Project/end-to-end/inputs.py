"""Debounce panel wiring and turn held controls into single press events."""

RESET_HOLD_SECONDS = 2


class Stable:
    def __init__(self, delay):
        self.delay = delay
        self.candidate = self.value = None
        self.changed_at = 0
        self.settled = False

    def update(self, value, now):
        if value != self.candidate:
            self.candidate = value
            self.changed_at = now
        self.settled = now - self.changed_at >= self.delay
        if self.settled:
            self.value = value
        return self.value


class Controls:
    def __init__(self):
        self.buttons = Stable(0.035)
        self.previous = None
        self.chord_since = None
        self.reset_sent = False

    def reset_progress(self, now):
        if self.chord_since is None:
            return None
        return min(1, (now - self.chord_since) / RESET_HOLD_SECONDS)

    def update(self, held, now):
        current = self.buttons.update(frozenset(held), now)
        if current is None:
            return
        previous = self.previous
        self.previous = current
        if previous is not None and "green" in previous - current:
            return "green-release"
        if {"prev", "next"} <= current:
            if self.chord_since is None:
                self.chord_since = now
            if not self.reset_sent and self.reset_progress(now) >= 1:
                self.reset_sent = True
                return "reset"
            return
        self.chord_since = None
        self.reset_sent = False
        if previous is not None:
            for button in ("green", "wheel", "prev", "next"):
                if button in current - previous:
                    return button
