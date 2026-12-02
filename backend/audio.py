from pathlib import Path

import pygame


SOUNDS_DIR = Path(__file__).resolve().parent / "sounds"
NOTE_FILES = {
    "DÓ": "do.wav",
    "RÉ": "re.wav",
    "MI": "mi.wav",
    "FÁ": "fa.wav",
    "SOL": "sol.wav",
    "LÁ": "la.wav",
    "SI": "si.wav",
}


class NotePlayer:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=1)

        self.sons = {
            nota: pygame.mixer.Sound(str(SOUNDS_DIR / arquivo))
            for nota, arquivo in NOTE_FILES.items()
        }

    def tocar(self, nota):
        self.sons[nota].play()
