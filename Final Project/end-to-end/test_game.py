import itertools
import unittest

from audio import CUES
from game import EMPTY_PANEL, SOLUTION, Game, Input, Stage
from inputs import Controls, Stable
from screen import render


def mapping(ports):
    return tuple((port + 4,) for port in ports) + tuple(
        (ports.index(port),) for port in range(4)
    )


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.now = 0

    def step(self, expected=None, **kwargs):
        self.now += 0.05
        event = self.game.step(Input(now=self.now, **kwargs))
        self.assertEqual(event, expected)
        if event:
            self.assertIn(event, CUES)
        self.assertEqual(render(self.game).size, (240, 135))

    def tune(self, x, y, x_ticks, y_ticks):
        for tick in range(max(x_ticks, y_ticks)):
            self.step(x=x if tick < x_ticks else 0, y=y if tick < y_ticks else 0)
        self.step()
        self.now += 0.85
        self.step()
        self.now += 0.07
        self.step("lock")

    def reach_decoder(self, turn=-24):
        self.step("failure", pressed="green")
        self.step("advance", pressed="wheel", position=100,
                  panel=mapping((0, 1, 2, 3)), panel_stable=False)
        self.step("failure", pressed="wheel", position=100)
        self.step("advance", pressed="wheel", position=100 + turn)
        self.tune(1, 1, 12, 15)
        self.assertEqual(self.game.stage, Stage.RECORD)
        self.assertEqual(self.game.clue, 0)
        self.step("failure", pressed="prev")
        self.step("advance", pressed="next")
        self.tune(1, -1, 25, 13)
        self.assertEqual(self.game.stage, Stage.DECODER)
        self.assertEqual(self.game.clue, 1)

    def test_playthrough_all_complete_patch_permutations_and_reset(self):
        self.reach_decoder()
        self.step("page", pressed="prev")
        self.assertEqual(self.game.clue, 0)
        self.step("page", pressed="prev")
        self.assertIsNone(self.game.clue)
        self.step("failure", pressed="wheel", position=76)
        self.step("failure", pressed="green", panel=SOLUTION)
        self.step("unlock", pressed="wheel", position=70)
        self.assertEqual(self.game.stage, Stage.PATCH)
        self.step("failure", pressed="green", panel_stable=False, panel=SOLUTION)
        self.step("failure", pressed="green", panel=EMPTY_PANEL)

        same_side = ((1,), (0,)) + ((),) * 6
        self.step("failure", panel=same_side)
        self.step("failure", pressed="green", panel=same_side)
        self.step("unplug", panel=EMPTY_PANEL)
        for ports in itertools.permutations(range(4)):
            panel = mapping(ports)
            if panel != SOLUTION:
                self.step("failure", pressed="green", panel=panel)
                self.assertEqual(self.game.stage, Stage.PATCH)

        self.step("unplug", panel=SOLUTION)
        self.assertEqual(self.game.stage, Stage.PATCH)
        self.step("complete", pressed="green", panel=SOLUTION)
        self.assertEqual(self.game.stage, Stage.COMPLETE)
        self.step("failure", pressed="green", panel=SOLUTION)
        self.step("advance", pressed="reset")
        self.assertEqual(self.game.stage, Stage.HOME)
        self.assertIsNone(self.game.clue)

    def test_wheel_wraps_after_multiple_turns_in_other_encoder_direction(self):
        self.reach_decoder(turn=24)
        self.step("unlock", pressed="wheel", position=100 + 24 * 3 + 6)


class InputTests(unittest.TestCase):
    def test_patch_stability_requires_continuous_dwell(self):
        panel = Stable(0.35)
        panel.update(SOLUTION, 0)
        self.assertFalse(panel.settled)
        panel.update(SOLUTION, 0.36)
        self.assertTrue(panel.settled)
        self.assertEqual(panel.update(EMPTY_PANEL, 0.4), SOLUTION)
        self.assertFalse(panel.settled)
        panel.update(SOLUTION, 0.5)
        self.assertFalse(panel.settled)
        panel.update(SOLUTION, 0.86)
        self.assertTrue(panel.settled)

    def test_one_press_per_hold_and_reset_chord(self):
        controls = Controls()
        for held, now, expected in (
            (set(), 0, None), (set(), 0.05, None),
            ({"wheel"}, 0.1, None), ({"wheel"}, 0.15, "wheel"),
            ({"wheel"}, 0.3, None), (set(), 0.4, None), (set(), 0.45, None),
            ({"prev", "next"}, 0.5, None), ({"prev", "next"}, 0.55, None),
            ({"prev", "next"}, 2.6, "reset"), ({"prev", "next"}, 3, None),
        ):
            self.assertEqual(controls.update(held, now), expected)


if __name__ == "__main__":
    unittest.main()
