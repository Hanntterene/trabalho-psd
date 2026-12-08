import unittest
from unittest.mock import patch

import numpy as np

from audio.analysis import analyze_audio, is_silent_audio
from audio.music import frequency_to_note_name
from audio.pitch import estimate_fundamental_frequency
from audio.preprocessing import preprocess_audio
from audio.segmentation import segment_notes


class EstimateFundamentalFrequencyTests(unittest.TestCase):
    sample_rate = 44_100

    def make_tone(self, frequency, duration=0.5):
        time = np.arange(int(self.sample_rate * duration)) / self.sample_rate
        return np.sin(2 * np.pi * frequency * time)

    def test_estimates_sine_frequency(self):
        frequency = estimate_fundamental_frequency(
            self.make_tone(440), self.sample_rate
        )
        self.assertIsNotNone(frequency)
        self.assertAlmostEqual(frequency, 440, delta=1)

    def test_pipeline_estimates_high_frequency(self):
        notes = analyze_audio(
            self.make_tone(3300, duration=0.5),
            self.sample_rate,
        )
        self.assertEqual(len(notes), 1)
        self.assertIsNotNone(notes[0].frequency_hz)
        self.assertAlmostEqual(notes[0].frequency_hz, 3300, delta=66)

    def test_low_frequency_uses_the_regular_pitch_estimator(self):
        sample_rate = self.sample_rate
        time_axis = np.arange(round(sample_rate * 0.3)) / sample_rate
        samples = (
            0.01 * np.sin(2 * np.pi * 55 * time_axis)
            + 0.2 * np.sin(2 * np.pi * 110 * time_axis)
            + 0.3 * np.sin(2 * np.pi * 165 * time_axis)
            + 0.8 * np.sin(2 * np.pi * 220 * time_axis)
        )

        with patch(
            "audio.analysis.estimate_fundamental_frequency",
            return_value=220.0,
        ) as estimate:
            notes = analyze_audio(samples, sample_rate)

        estimate.assert_called_once()
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0].frequency_hz, 220.0)
        self.assertEqual(notes[0].note_name, "A")
        self.assertIsNone(notes[0].recognition_error)

    def test_frequency_at_low_limit_is_not_flagged_as_below_limit(self):
        notes = analyze_audio(
            self.make_tone(100, duration=0.5),
            self.sample_rate,
        )

        self.assertEqual(len(notes), 1)
        self.assertIsNone(notes[0].recognition_error)
        self.assertAlmostEqual(notes[0].frequency_hz, 100, delta=3)

    def test_estimates_fundamental_with_stronger_second_harmonic(self):
        time = np.arange(self.sample_rate // 2) / self.sample_rate
        samples = np.sin(2 * np.pi * 220 * time) + 1.2 * np.sin(
            2 * np.pi * 440 * time
        )
        frequency = estimate_fundamental_frequency(samples, self.sample_rate)
        self.assertIsNotNone(frequency)
        self.assertAlmostEqual(frequency, 220, delta=1)

    def test_returns_none_for_silence(self):
        frequency = estimate_fundamental_frequency(
            np.zeros(self.sample_rate // 2), self.sample_rate
        )
        self.assertIsNone(frequency)

    def test_silence_detection_uses_absolute_rms_before_normalization(self):
        quiet_tone = 0.01 * self.make_tone(440, duration=0.5)
        audible_tone = 0.1 * self.make_tone(440, duration=0.5)

        self.assertTrue(is_silent_audio(quiet_tone, self.sample_rate))
        self.assertFalse(is_silent_audio(audible_tone, self.sample_rate))
        self.assertEqual(analyze_audio(quiet_tone, self.sample_rate), [])

    def test_rejects_stereo_input(self):
        with self.assertRaises(ValueError):
            estimate_fundamental_frequency(
                np.zeros((100, 2)), self.sample_rate
            )

    def test_preprocessing_normalizes_and_filters_out_of_band_noise(self):
        time = np.arange(self.sample_rate) / self.sample_rate
        signal = 0.2 * np.sin(2 * np.pi * 440 * time)
        signal += 0.5 * np.sin(2 * np.pi * 9000 * time)

        processed = preprocess_audio(signal, self.sample_rate)

        self.assertAlmostEqual(np.max(np.abs(processed)), 1.0, places=6)
        tone_440 = np.sin(2 * np.pi * 440 * time)
        tone_9000 = np.sin(2 * np.pi * 9000 * time)
        original_ratio = abs(np.dot(signal, tone_9000) / np.dot(signal, tone_440))
        filtered_ratio = abs(
            np.dot(processed, tone_9000) / np.dot(processed, tone_440)
        )
        self.assertLess(filtered_ratio, original_ratio * 0.05)

    def test_segments_notes_using_short_term_energy(self):
        tone = self.make_tone(440, duration=0.25)
        silence = np.zeros(int(self.sample_rate * 0.15))
        samples = np.concatenate((tone, silence, tone))

        segments = segment_notes(samples, self.sample_rate)

        self.assertEqual(len(segments), 2)
        self.assertLess(segments[0][1], segments[1][0])

    def test_analyzes_notes_as_relative_semitones(self):
        first = self.make_tone(440, duration=0.30)
        silence = np.zeros(int(self.sample_rate * 0.15))
        second = self.make_tone(440 * 2 ** (2 / 12), duration=0.45)
        samples = np.concatenate((first, silence, second))

        notes = analyze_audio(samples, self.sample_rate)

        self.assertEqual(len(notes), 2)
        self.assertAlmostEqual(notes[0].frequency_hz, 440, delta=2)
        self.assertAlmostEqual(notes[1].frequency_hz, 440 * 2 ** (2 / 12), delta=2)
        self.assertEqual(
            [note.relative_semitones for note in notes],
            [0, 2],
        )
        self.assertEqual([note.note_name for note in notes], ["A", "B"])

    def test_frequency_to_note_name_ignores_octave(self):
        self.assertEqual(frequency_to_note_name(440), "A")
        self.assertEqual(frequency_to_note_name(880), "A")
        self.assertEqual(frequency_to_note_name(261.625565), "C")
        self.assertIsNone(frequency_to_note_name(None))

    def test_frequency_to_note_name_rejects_invalid_frequency(self):
        for frequency in (0, -440, float("inf"), float("nan")):
            with self.subTest(frequency=frequency):
                with self.assertRaises(ValueError):
                    frequency_to_note_name(frequency)


if __name__ == "__main__":
    unittest.main()
