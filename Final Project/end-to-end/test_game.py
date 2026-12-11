import itertools
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from audio import CUES, DIALOGUE, SEQUENCES
from game import EMPTY_PANEL, SOLUTION, Game, Input, Stage
from inputs import Controls, Stable
from radio_screen import render_radio
from screen import render, render_receiver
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

    def tune(self, ticks, event):
        for _ in range(ticks - 1):
            self.step(x=1)
        self.step(event, x=1)

    def reach_decoder(self, turn=-24):
        self.step("failure", pressed="green")
        self.step("advance", pressed="wheel", position=100,
                  panel=mapping((0, 1, 2, 3)), panel_stable=False)
        self.step("failure", pressed="wheel", position=100)
        self.step("calibrated", pressed="wheel", position=100 + turn)
        self.assertEqual(self.game.stage, Stage.READY)
        self.step(pressed="next")
        self.game.audio_finished("briefing")
        self.assertEqual(self.game.stage, Stage.READY)
        self.step("start", pressed="green")
        self.game.audio_finished("advance")
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.game.audio_finished("briefing")
        self.assertEqual(self.game.stage, Stage.SIGNAL)
        self.tune(11, "lock")
        self.assertEqual(self.game.stage, Stage.RECORD)
        self.assertLess(self.game.frequency, 3.0)
        self.step(pressed="next")
        self.game.audio_finished("lock")
        self.assertEqual(self.game.stage, Stage.RECORD)
        self.game.audio_finished("chatter")
        self.assertEqual(self.game.stage, Stage.SIGNAL)
        self.assertEqual(self.game.signal, 1)
        self.tune(23, "line-open")
        self.assertEqual(self.game.stage, Stage.DECODER)

    def test_playthrough_all_complete_patch_permutations_and_reset(self):
        self.reach_decoder()
        decoder_clues = render_radio(self.game).tobytes()
        self.step(pressed="prev")
        self.step(pressed="next")
        self.assertEqual(render_radio(self.game).tobytes(), decoder_clues)
        self.step("failure", pressed="wheel", position=76)
        self.assertEqual(self.game.stage, Stage.DECODER)
        self.step("failure", pressed="green", panel=SOLUTION)
        self.step("unlock", pressed="wheel", position=70)
        self.assertEqual(self.game.stage, Stage.PATCH)
        dispatches = render_radio(self.game).tobytes()
        self.step(pressed="next", position=70)
        self.assertEqual(render_radio(self.game).tobytes(), dispatches)
        self.step(position=68)
        self.assertTrue(self.game.decoder_moved)
        self.assertNotEqual(render_radio(self.game).tobytes(), dispatches)
        self.step(position=70)
        self.assertFalse(self.game.decoder_moved)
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
        self.step("reset", pressed="reset", position=70)
        self.assertEqual(self.game.stage, Stage.READY)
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
                self.game.audio_finished("failure-ended")
                self.now += 1800
                self.step(pressed="prev")
                self.assertEqual(self.game.ending, "proceed")
                self.step("start", pressed="green", position=130)
                self.assertEqual(self.game.stage, Stage.BRIEFING)
                self.assertIsNone(self.game.ending)
                self.assertTrue(self.game.decoder_aligned(130))

    def test_wheel_wraps_after_multiple_turns_in_other_encoder_direction(self):
        self.reach_decoder(turn=24)
        self.step("unlock", pressed="wheel", position=100 + 24 * 3 + 6)

    def test_decoder_tolerates_one_count_near_the_target_in_either_direction(self):
        for turn in (19, 20, -19, -20):
            direction = 1 if turn > 0 else -1
            for offset, event in ((3, "failure"), (4, "unlock"), (5, "unlock"),
                                  (6, "unlock"), (7, "failure")):
                with self.subTest(turn=turn, offset=offset):
                    self.game = Game(wheel_turn=turn, wheel_home=100)
                    self.game.stage = Stage.DECODER
                    position = 100 + 2 * turn + direction * offset
                    self.step(event, pressed="wheel", position=position)

    def test_saved_calibration_skips_setup_and_can_be_replaced_from_standby(self):
        self.game = Game(wheel_turn=-24)
        self.assertEqual(self.game.stage, Stage.READY)
        self.step("recalibrate", pressed="reset")
        self.step("advance", pressed="wheel", position=10)
        self.step("failure", pressed="wheel", position=11)
        self.assertEqual(self.game.turn, -24)
        self.step("calibrated", pressed="wheel", position=34)
        self.assertEqual((self.game.home, self.game.turn), (34, 24))
        self.step("start", pressed="green", position=25)
        self.game.audio_finished("briefing")
        self.tune(11, "lock")
        self.game.audio_finished("chatter")
        self.tune(23, "line-open")
        self.step("unlock", pressed="wheel", position=40)
        self.step("reset", pressed="reset", position=14)
        self.assertEqual(self.game.stage, Stage.READY)
        self.assertEqual((self.game.home, self.game.turn), (34, 24))

    def test_receiver_only_keeps_clue_browsing(self):
        self.game = Game(browse_clues=True)
        self.reach_decoder(turn=24)
        self.step("page", pressed="next")
        self.assertEqual(self.game.clue, 0)
        self.step("unlock", pressed="wheel", position=130)
        self.assertEqual(self.game.clue, "dispatch-a")
        self.step("page", pressed="next", position=130)
        self.assertEqual(self.game.clue, "dispatch-b")

    def test_releasing_an_unfinished_hold_lets_briefing_end(self):
        self.game = Game(wheel_turn=24)
        self.step("start", pressed="green")
        self.game.audio_finished("briefing", reset_held=True)
        self.assertEqual(self.game.stage, Stage.BRIEFING)
        self.game.audio_finished(None)
        self.assertEqual(self.game.stage, Stage.SIGNAL)

    def test_timeout_requires_a_fresh_start_even_after_an_idle_period(self):
        self.game = Game(wheel_turn=24, session_seconds=1)
        self.now = 300
        self.step()
        self.assertIsNone(self.game.seconds_left)
        self.step("start", pressed="green")
        self.assertEqual(self.game.seconds_left, 1)
        self.now += 1
        self.step("report-timeout", pressed="green")
        self.game.audio_finished("timeout-ended")
        self.assertEqual(self.game.ending, "timeout")
        self.now += 1800
        self.step(pressed="green-release")
        self.assertEqual(self.game.stage, Stage.COMPLETE)
        self.step("standby", pressed="green")
        self.assertEqual(self.game.stage, Stage.READY)
        self.assertIsNone(self.game.seconds_left)
        self.step(pressed="green-release")
        self.step("start", pressed="green")
        self.assertEqual(self.game.seconds_left, 1)

    def test_success_waits_for_the_spoken_ending_then_returns_to_standby(self):
        self.game = Game(wheel_turn=24, success_reset_seconds=2)
        self.reach_decoder_from_saved_turn()
        self.step("unlock", pressed="wheel", position=6)
        self.step("contact", pressed="green", panel=SOLUTION)
        self.step("complete", pressed="prev")
        self.now += 60
        self.step()
        self.assertIsNone(self.game.seconds_left)
        self.game.audio_finished("success-ended")
        self.assertEqual(self.game.seconds_left, 2)
        self.now += 1
        self.step()
        self.assertEqual(self.game.seconds_left, 1)
        self.now += 1
        self.step("standby", position=18)
        self.assertEqual(self.game.stage, Stage.READY)
        self.assertTrue(self.game.decoder_aligned(6))
        self.assertIsNone(self.game.seconds_left)
        self.step("start", pressed="green", position=18)
        self.assertEqual(self.game.stage, Stage.BRIEFING)

    def reach_decoder_from_saved_turn(self):
        self.step("start", pressed="green")
        self.game.audio_finished("briefing")
        self.tune(11, "lock")
        self.game.audio_finished("chatter")
        self.tune(23, "line-open")

    def test_all_endings_play_a_spoken_game_over_line(self):
        for event in ("complete", "report-proceed", "report-timeout"):
            self.assertIn("over", DIALOGUE[SEQUENCES[event][-1]]["text"])

    def test_hdmi_handoff_tracks_signal_without_showing_the_waveform(self):
        self.game.stage = Stage.SIGNAL
        receiver = render_receiver(self.game)
        hdmi = render_radio(self.game)
        self.assertEqual(hdmi.size, (880, 495))

        self.game.frequency += 1
        self.assertNotEqual(render_receiver(self.game).tobytes(), receiver.tobytes())
        self.assertEqual(render_radio(self.game).tobytes(), hdmi.tobytes())

        self.game.signal = 1
        self.assertNotEqual(render_radio(self.game).tobytes(), hdmi.tobytes())

    def test_receiver_uses_full_screen_reset_views_in_dual_display_mode(self):
        self.game.stage = Stage.TALK
        idle = render_receiver(self.game)
        self.game.stage = Stage.COMPLETE
        self.game.ending = "proceed"
        prompt = render_receiver(self.game)
        holding = render_receiver(self.game, reset_progress=0.5)
        self.game.stage = Stage.HOME
        completed = render_receiver(self.game, reset_complete=True)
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
