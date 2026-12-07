"""Pipeline de análise: pré-processamento, notas e alturas relativas."""

from dataclasses import dataclass
from typing import Optional

import numpy as np

from audio.pitch import estimate_fundamental_frequency
from audio.music import frequency_to_note_name
from audio.preprocessing import preprocess_audio
from audio.segmentation import segment_notes


@dataclass(frozen=True)
class AnalyzedNote:
    """Nota detectada e seu intervalo em relação à primeira nota estimada."""

    start_seconds: float
    end_seconds: float
    frequency_hz: Optional[float]
    note_name: Optional[str]
    relative_semitones: Optional[int]


def analyze_audio(samples, sample_rate):
    """Analisa uma gravação mono e retorna as notas detectadas em sequência."""
    processed = preprocess_audio(samples, sample_rate)
    segments = segment_notes(processed, sample_rate)

    frequencies = []
    for start, end in segments:
        frequencies.append(
            estimate_fundamental_frequency(processed[start:end], sample_rate)
        )

    reference_frequency = next(
        (frequency for frequency in frequencies if frequency is not None),
        None,
    )
    notes = []
    for (start, end), frequency in zip(segments, frequencies):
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
            )
        )
    return notes
