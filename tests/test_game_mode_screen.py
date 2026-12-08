import unittest
from unittest.mock import Mock

import pygame

from ui.game_mode_screen import GameModeScreen


class GameModeScreenTests(unittest.TestCase):
    def test_clicking_a_mode_opens_that_mode(self):
        screen = GameModeScreen.__new__(GameModeScreen)
        screen.opcoes = (
            ("JOGO FÁCIL", "facil"),
            ("JOGO DIFÍCIL", "dificil"),
        )
        screen.botoes = [
            pygame.Rect(0, 0, 20, 20),
            pygame.Rect(40, 0, 20, 20),
        ]
        screen.botao_voltar = pygame.Rect(80, 0, 20, 20)
        screen.ao_escolher = Mock()
        screen.ao_voltar = Mock()
        evento = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=screen.botoes[1].center,
        )

        screen.handle_events([evento])

        screen.ao_escolher.assert_called_once_with("dificil")
        screen.ao_voltar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
