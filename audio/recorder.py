"""Gravação de áudio controlada pela interface do jogo."""

from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write


SAMPLE_RATE = 44_100
OUTPUT_FILE = Path(__file__).resolve().parent / "gravacoes" / "gravacao_jogo.wav"


class AudioRecorderError(RuntimeError):
    """Erro ao iniciar, encerrar ou salvar uma gravação."""


class AudioRecorder:
    def __init__(self, output_file=OUTPUT_FILE):
        self.output_file = Path(output_file)
        self._stream = None
        self._chunks = []
        self._callback_error = None

    @property
    def is_recording(self):
        return self._stream is not None

    def start(self):
        if self.is_recording:
            raise AudioRecorderError("Já existe uma gravação em andamento.")

        self._chunks.clear()
        self._callback_error = None
        try:
            self._stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="float32",
                callback=self._receive_audio,
            )
            self._stream.start()
        except sd.PortAudioError as error:
            stream = self._stream
            self._stream = None
            if stream is not None:
                stream.close()
            raise AudioRecorderError(
                f"Não foi possível iniciar o microfone: {error}",
            ) from error

    def stop(self):
        if not self.is_recording:
            raise AudioRecorderError("Não há gravação em andamento.")

        stream = self._stream
        self._stream = None
        self._close_stream(stream)

        if self._callback_error is not None:
            error = self._callback_error
            self._chunks.clear()
            raise AudioRecorderError(f"Falha durante a captura de áudio: {error}")
        if not self._chunks:
            raise AudioRecorderError("A gravação não recebeu amostras de áudio.")

        samples = np.concatenate(self._chunks, axis=0).reshape(-1)
        pcm16 = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
        try:
            self.output_file.parent.mkdir(parents=True, exist_ok=True)
            write(self.output_file, SAMPLE_RATE, pcm16)
        except OSError as error:
            self._chunks.clear()
            raise AudioRecorderError(
                f"Não foi possível salvar a gravação: {error}",
            ) from error

        self._chunks.clear()
        return self.output_file

    def cancel(self):
        if not self.is_recording:
            return

        stream = self._stream
        self._stream = None
        self._close_stream(stream)
        self._chunks.clear()
        self._callback_error = None

    def _receive_audio(self, indata, _frames, _time_info, status):
        if status:
            self._callback_error = str(status)
        self._chunks.append(indata.copy())

    @staticmethod
    def _close_stream(stream):
        try:
            try:
                stream.stop()
            finally:
                stream.close()
        except sd.PortAudioError as error:
            raise AudioRecorderError(
                f"Não foi possível encerrar o microfone: {error}",
            ) from error
