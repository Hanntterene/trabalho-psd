"""Geração e reprodução das sete notas usadas pelo jogo."""

from io import BytesIO
import wave

import numpy as np
import pygame

from audio.pitch import Note


SAMPLE_RATE = 44_100
DURATION_SECONDS = 0.75
AMPLITUDE = 0.5

NOTE_FREQUENCIES = {
    Note.DO: 261.63,
    Note.RE: 293.66,
    Note.MI: 329.63,
    Note.FA: 349.23,
    Note.SOL: 392.00,
    Note.LA: 440.00,
    Note.SI: 493.88,
}

NOTE_NAMES = tuple(note.label for note in Note)
_NOTES_BY_LABEL = {note.label: note for note in Note}
_SOUNDS = {}


def _resolve_note(note):
    if isinstance(note, str):
        resolved_note = _NOTES_BY_LABEL.get(note.strip().upper())
        if resolved_note is None:
            raise ValueError(f"Nota não reconhecida: {note}.")
        return resolved_note

    try:
        return Note(note)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Nota não reconhecida: {note}.") from error


def generate_note_samples(note):
    """Gera amostras de uma nota pura na frequência fundamental do jogo."""
    note = _resolve_note(note)
    sample_count = int(SAMPLE_RATE * DURATION_SECONDS)
    time_axis = np.arange(sample_count, dtype=np.float32) / SAMPLE_RATE
    samples = AMPLITUDE * np.sin(
        2 * np.pi * NOTE_FREQUENCIES[note] * time_axis
    )
    samples = samples.astype(np.float32)

    fade_samples = min(int(SAMPLE_RATE * 0.01), sample_count // 2)
    fade = np.linspace(0, 1, fade_samples, endpoint=False, dtype=np.float32)
    samples[:fade_samples] *= fade
    samples[-fade_samples:] *= fade[::-1]
    return samples


def _create_sound(note):
    samples = generate_note_samples(note)
    pcm16 = np.round(samples * 32767).astype("<i2")
    wav_buffer = BytesIO()
    with wave.open(wav_buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm16.tobytes())
    wav_buffer.seek(0)
    return pygame.mixer.Sound(file=wav_buffer)


def _get_sound(note):
    note = _resolve_note(note)
    if not pygame.mixer.get_init():
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)

    if note not in _SOUNDS:
        _SOUNDS[note] = _create_sound(note)
    return _SOUNDS[note]


def play_note(note):
    """Toca uma nota pelo Enum ou pelo nome exibido no jogo."""
    return _get_sound(note).play()


class NotePlayer:
    def __init__(self):
        self.sons = {
            note.label: _get_sound(note)
            for note in Note
        }

    def tocar(self, note):
        """Toca uma nota pelo Enum ou pelo nome exibido no jogo."""
        note = _resolve_note(note)
        return self.sons[note.label].play()


def play_example_notes():
    """Toca as sete notas do jogo em sequência."""
    for note in Note:
        channel = play_note(note)
        while channel.get_busy():
            pygame.time.wait(10)


if __name__ == "__main__":
    play_example_notes()
