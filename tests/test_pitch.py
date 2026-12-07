import unittest

import numpy as np

from audio.pitch import estimate_fundamental_frequency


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

    def test_rejects_stereo_input(self):
        with self.assertRaises(ValueError):
            estimate_fundamental_frequency(
                np.zeros((100, 2)), self.sample_rate
            )


if __name__ == "__main__":
    unittest.main()
