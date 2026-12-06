import itertools
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from audio import CUES, SEQUENCES
from game import EMPTY_PANEL, SOLUTION, Game, Input, Stage
from inputs import Controls, Stable
from radio_screen import render_radio
from screen import render, render_pitft
from wheel_calibration import load_turn, save_turn


def mapping(ports):
    return tuple((port + 4,) for port in ports) + tuple(
        (ports.index(port),) for port in range(4)
    )


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(voice_enabled=True)
        self.now = 0

    def step(self, expected=None, **kwargs):
        self.now += 0.05
        event = self.game.step(Input(now=self.now, **kwargs))
        self.assertEqual(event, expected)
        if event and event != "read-report":
            self.assertIn(event, CUES.keys() | SEQUENCES.keys())
        self.assertEqual(render(self.game).size, (240, 135))

    def tune(self, x, y, x_ticks, y_ticks, lock_event):
        for tick in range(max(x_ticks, y_ticks)):
            self.step(x=x if tick < x_ticks else 0, y=y if tick < y_ticks else 0)
        self.step()
        self.now += 0.85
        self.step()
        self.now += 0.07
        self.step(lock_event)

    def reach_decoder(self, turn=-24):
        self.step("failure", pressed="green")
        self.step("advance", pressed="wheel", position=100,
                  panel=mapping((0, 1, 2, 3)), panel_stable=False)
        self.step("failure", pressed="wheel", position=100)
        self.step("calibrated", pressed="wheel", position=100 + turn)
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.step(pressed="next")
        self.game.audio_finished("advance")
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.game.audio_finished("briefing")
        self.assertEqual(self.game.stage, Stage.SIGNAL)
        self.tune(1, 1, 12, 15, "lock")
        self.assertEqual(self.game.stage, Stage.RECORD)
        self.assertEqual(self.game.clue, 0)
        self.step(pressed="next")
        self.game.audio_finished("lock")
        self.assertEqual(self.game.stage, Stage.RECORD)
        self.game.audio_finished("chatter")
        self.assertEqual(self.game.stage, Stage.SIGNAL)
        self.assertEqual(self.game.signal, 1)
        self.tune(1, -1, 25, 13, "line-open")
        self.assertEqual(self.game.stage, Stage.DECODER)
        self.assertIsNone(self.game.clue)

    def test_playthrough_all_complete_patch_permutations_and_reset(self):
        self.reach_decoder()
        self.step("page", pressed="prev")
        self.assertEqual(self.game.clue, 1)
        self.step("page", pressed="prev")
        self.assertEqual(self.game.clue, 0)
        self.step("page", pressed="prev")
        self.assertIsNone(self.game.clue)
        self.step("failure", pressed="wheel", position=76)
        self.assertEqual(self.game.stage, Stage.DECODER)
        self.assertIsNone(self.game.clue)
        self.step("failure", pressed="green", panel=SOLUTION)
        self.step("unlock", pressed="wheel", position=70)
        self.assertEqual(self.game.stage, Stage.PATCH)
        self.assertEqual(self.game.clue, "dispatch-a")
        for control, page in (("next", "dispatch-b"), ("next", None),
                              ("prev", "dispatch-b"), ("prev", "dispatch-a"),
                              ("prev", 1), ("next", "dispatch-a")):
            self.step("page", pressed=control)
            self.assertEqual(self.game.clue, page)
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
        self.step("contact", pressed="green", panel=SOLUTION)
        self.assertEqual(self.game.stage, Stage.TALK)
        self.step(pressed="green-release")
        self.assertEqual(self.game.stage, Stage.TALK)
        self.step("mic", pressed="green")
        self.assertTrue(self.game.talking)
        self.step("read-report", pressed="green-release")
        self.assertEqual(self.game.submit_report(None), "report-unclear")
        self.assertEqual(self.game.stage, Stage.TALK)
        self.step("mic", pressed="green")
        self.step("read-report", pressed="green-release")
        self.assertEqual(self.game.submit_report("cancel"), "complete")
        self.assertEqual(self.game.stage, Stage.COMPLETE)
        self.assertEqual(self.game.ending, "cancel")
        self.assertIsNone(self.game.clue)
        self.step("failure", pressed="green", panel=SOLUTION)
        self.step("restart", pressed="reset")
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.assertIsNone(self.game.ending)
        self.assertIsNone(self.game.clue)
        self.assertTrue(self.game.voice_enabled)

    def test_screen_button_report_without_microphone(self):
        self.game = Game()
        self.reach_decoder(turn=24)
        self.step("unlock", pressed="wheel", position=130)
        self.step("contact", pressed="green", panel=SOLUTION)
        self.step("failure", pressed="green")
        self.step("complete", pressed="prev")
        self.assertEqual(self.game.stage, Stage.COMPLETE)

    def test_proceed_finishes_via_button_or_voice(self):
        for spoken in (False, True):
            with self.subTest(spoken=spoken):
                self.game = Game(voice_enabled=spoken)
                self.reach_decoder(turn=24)
                self.step("unlock", pressed="wheel", position=130)
                self.step("contact", pressed="green", panel=SOLUTION)
                if spoken:
                    self.step("mic", pressed="green")
                    self.step("read-report", pressed="green-release")
                    self.assertEqual(self.game.submit_report("proceed"), "report-proceed")
                else:
                    self.step("report-proceed", pressed="next")
                self.assertEqual(self.game.stage, Stage.COMPLETE)
                self.assertEqual(self.game.ending, "proceed")
                self.assertIsNone(self.game.submit_report("cancel"))
                self.step("failure", pressed="prev")
                self.assertEqual(self.game.ending, "proceed")
                self.step("restart", pressed="reset")
                self.assertIsNone(self.game.ending)

    def test_wheel_wraps_after_multiple_turns_in_other_encoder_direction(self):
        self.reach_decoder(turn=24)
        self.step("unlock", pressed="wheel", position=100 + 24 * 3 + 6)

    def test_saved_calibration_skips_setup_and_can_be_replaced_during_briefing(self):
        self.game = Game(wheel_turn=-24)
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.game.audio_finished("briefing", reset_held=True)
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.step("recalibrate", pressed="reset")
        self.step("advance", pressed="wheel", position=10)
        self.step("failure", pressed="wheel", position=11)
        self.assertEqual(self.game.turn, -24)
        self.step("calibrated", pressed="wheel", position=34)
        self.assertEqual((self.game.home, self.game.turn), (34, 24))
        self.game.audio_finished("briefing")
        self.assertEqual(self.game.stage, Stage.SIGNAL)
        self.tune(1, 1, 12, 15, "lock")
        self.game.audio_finished("chatter")
        self.tune(1, -1, 25, 13, "line-open")
        self.step("unlock", pressed="wheel", position=40)
        self.step("restart", pressed="reset")
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.assertEqual((self.game.home, self.game.turn), (34, 24))

    def test_releasing_an_unfinished_hold_lets_briefing_end(self):
        self.game = Game(wheel_turn=24)
        self.game.audio_finished("briefing", reset_held=True)
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.game.audio_finished(None)
        self.assertEqual(self.game.stage, Stage.SIGNAL)

    def test_hdmi_handoff_tracks_signal_without_showing_the_waveform(self):
        self.game.stage = Stage.SIGNAL
        pitft = render_pitft(self.game)
        hdmi = render_radio(self.game)
        self.assertEqual(hdmi.size, (880, 495))

        self.game.frequency += 1
        self.assertNotEqual(render_pitft(self.game).tobytes(), pitft.tobytes())
        self.assertEqual(render_radio(self.game).tobytes(), hdmi.tobytes())

        self.game.signal = 1
        self.assertNotEqual(render_radio(self.game).tobytes(), hdmi.tobytes())

    def test_pitft_uses_full_screen_reset_views_in_dual_display_mode(self):
        self.game.stage = Stage.TALK
        idle = render_pitft(self.game)
        self.game.stage = Stage.COMPLETE
        prompt = render_pitft(self.game)
        holding = render_pitft(self.game, reset_progress=0.5)
        self.game.stage = Stage.HOME
        completed = render_pitft(self.game, reset_complete=True)
        self.assertEqual(idle.size, (240, 135))
        self.assertEqual(len(idle.getcolors()), 1)
        self.assertEqual(len({frame.tobytes() for frame in (idle, prompt, holding, completed)}), 4)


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
            (set(), 3.1, None), (set(), 3.15, None),
            ({"green"}, 3.2, None), ({"green"}, 3.25, "green"),
            (set(), 3.3, None), (set(), 3.35, "green-release"),
            (set(), 3.4, None),
        ):
            self.assertEqual(controls.update(held, now), expected)


class WheelCalibrationTests(unittest.TestCase):
    def test_first_save_and_failed_replacement(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config" / "wheel-36.json"
            self.assertIsNone(load_turn(path))
            positions = []
            save_turn(path, -24, 96, positions.append)
            self.assertEqual(load_turn(path), -24)
            self.assertEqual(positions, [0])
            with patch.object(Path, "replace", side_effect=OSError("read-only")):
                with self.assertRaises(OSError):
                    save_turn(path, 24, 48, positions.append)
            self.assertEqual(load_turn(path), -24)
            self.assertEqual(positions, [0, 0, 48])
            self.assertEqual(list(path.parent.iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
