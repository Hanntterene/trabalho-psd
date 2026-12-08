"""Pipeline de análise: pré-processamento, notas e alturas relativas."""

from dataclasses import dataclass
from typing import Optional

import numpy as np

from audio.pitch import estimate_fundamental_frequency
from audio.music import frequency_to_note_name
from audio.preprocessing import preprocess_audio
from audio.segmentation import segment_notes


MIN_NOTE_DURATION_MS = 70.0
ABSOLUTE_SILENCE_RMS_THRESHOLD = 0.005
SILENCE_FRAME_MS = 20.0
SILENCE_HOP_MS = 10.0


@dataclass(frozen=True)
class AnalyzedNote:
    """Nota detectada e seu intervalo em relação à primeira nota estimada."""

    start_seconds: float
    end_seconds: float
    frequency_hz: Optional[float]
    note_name: Optional[str]
    relative_semitones: Optional[int]
    recognition_error: Optional[str] = None


def is_silent_audio(samples, sample_rate):
    """Detecta silêncio pelo RMS absoluto do sinal antes da normalização."""
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim != 1:
        raise ValueError("O sinal deve ser mono (um vetor unidimensional).")
    if sample_rate <= 0:
        raise ValueError("A taxa de amostragem deve ser positiva.")
    if not np.all(np.isfinite(samples)):
        raise ValueError("O sinal contém valores não finitos.")
    if samples.size == 0:
        return True

    centered = samples - np.mean(samples)
    frame_length = max(1, round(sample_rate * SILENCE_FRAME_MS / 1000))
    hop_length = max(1, round(sample_rate * SILENCE_HOP_MS / 1000))
    frame_length = min(frame_length, samples.size)
    last_start = samples.size - frame_length
    starts = list(range(0, last_start + 1, hop_length))
    if starts[-1] != last_start:
        starts.append(last_start)

    maximum_frame_rms = max(
        np.sqrt(np.mean(centered[start : start + frame_length] ** 2))
        for start in starts
    )
    return maximum_frame_rms < ABSOLUTE_SILENCE_RMS_THRESHOLD


def analyze_audio(samples, sample_rate):
    """Analisa uma gravação mono e retorna as notas detectadas em sequência."""
    if is_silent_audio(samples, sample_rate):
        return []

    processed = preprocess_audio(samples, sample_rate)
    segments = segment_notes(
        processed,
        sample_rate,
        min_note_duration_ms=0,
    )

    frequencies = []
    recognition_errors = []
    for start, end in segments:
        segment = processed[start:end]
        if (end - start) / sample_rate * 1000 < MIN_NOTE_DURATION_MS:
            frequencies.append(None)
            recognition_errors.append(
                "Nota não reconhecida: trecho curto demais"
            )
        else:
            frequency = estimate_fundamental_frequency(segment, sample_rate)
            frequencies.append(frequency)
            recognition_errors.append(
                None
                if frequency is not None
                else "Nota não reconhecida: frequência não estimável"
            )

    reference_frequency = next(
        (frequency for frequency in frequencies if frequency is not None),
        None,
    )
    notes = []
    for (start, end), frequency, recognition_error in zip(
        segments,
        frequencies,
        recognition_errors,
    ):
        if frequency is None or reference_frequency is None:
            relative_semitones = None
        else:
            relative_semitones = int(
                round(12 * np.log2(frequency / reference_frequency))
            )
        notes.append(
            AnalyzedNote(
                start_seconds=start / sample_rate,
                end_seconds=end / sample_rate,
                frequency_hz=frequency,
                note_name=frequency_to_note_name(frequency),
                relative_semitones=relative_semitones,
                recognition_error=recognition_error,
            )
        )
    return notes
