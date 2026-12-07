"""Conversão de frequências para classes de notas musicais."""

import math
from typing import Optional


NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
REFERENCE_FREQUENCY_HZ = 440.0
REFERENCE_MIDI_NOTE = 69


def frequency_to_note_name(frequency_hz: Optional[float]) -> Optional[str]:
    """Converte frequência para a nota temperada mais próxima, sem oitava."""
    if frequency_hz is None:
        return None
    if not math.isfinite(frequency_hz) or frequency_hz <= 0:
        raise ValueError("A frequência deve ser um valor finito e positivo.")

    semitones_from_a4 = 12 * math.log2(frequency_hz / REFERENCE_FREQUENCY_HZ)
    midi_note = REFERENCE_MIDI_NOTE + math.floor(semitones_from_a4 + 0.5)
    return NOTE_NAMES[midi_note % len(NOTE_NAMES)]
