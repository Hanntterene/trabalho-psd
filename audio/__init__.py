"""Captura e análise de áudio do MeowBeat."""

from audio.analysis import AnalyzedNote, analyze_audio, is_silent_audio
from audio.music import frequency_to_note_name
from audio.pitch import estimate_fundamental_frequency
from audio.preprocessing import preprocess_audio
from audio.segmentation import segment_notes

__all__ = [
    "AnalyzedNote",
    "analyze_audio",
    "estimate_fundamental_frequency",
    "frequency_to_note_name",
    "is_silent_audio",
    "preprocess_audio",
    "segment_notes",
]
