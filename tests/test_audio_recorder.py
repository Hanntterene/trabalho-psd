import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.io.wavfile import read

from audio.recorder import AudioRecorder, AudioRecorderError, SAMPLE_RATE


class FakeInputStream:
    def __init__(self, callback):
        self.callback = callback
        self.closed = False

    def start(self):
        samples = np.array([[0.5], [-0.5]], dtype=np.float32)
        self.callback(samples, len(samples), None, None)

    def stop(self):
        pass

    def close(self):
        self.closed = True


class AudioRecorderTests(unittest.TestCase):
    def test_stop_saves_captured_audio_as_mono_wav(self):
        with tempfile.TemporaryDirectory() as directory:
            output_file = Path(directory) / "gravacao.wav"
            streams = []

            def create_stream(**kwargs):
                stream = FakeInputStream(kwargs["callback"])
                streams.append(stream)
                return stream

            recorder = AudioRecorder(output_file)
            with patch("audio.recorder.sd.InputStream", side_effect=create_stream):
                recorder.start()
                saved_file = recorder.stop()

            sample_rate, samples = read(saved_file)
            self.assertEqual(saved_file, output_file)
            self.assertEqual(sample_rate, SAMPLE_RATE)
            self.assertEqual(samples.dtype, np.int16)
            self.assertEqual(samples.tolist(), [16383, -16383])
            self.assertTrue(streams[0].closed)
            self.assertFalse(recorder.is_recording)

    def test_cancel_closes_stream_without_saving(self):
        with tempfile.TemporaryDirectory() as directory:
            output_file = Path(directory) / "gravacao.wav"
            streams = []

            def create_stream(**kwargs):
                stream = FakeInputStream(kwargs["callback"])
                streams.append(stream)
                return stream

            recorder = AudioRecorder(output_file)
            with patch("audio.recorder.sd.InputStream", side_effect=create_stream):
                recorder.start()
                recorder.cancel()

            self.assertTrue(streams[0].closed)
            self.assertFalse(recorder.is_recording)
            self.assertFalse(output_file.exists())

    def test_stop_without_recording_raises_clear_error(self):
        recorder = AudioRecorder()

        with self.assertRaisesRegex(AudioRecorderError, "Não há gravação"):
            recorder.stop()


if __name__ == "__main__":
    unittest.main()
