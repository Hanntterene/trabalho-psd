import unittest
from unittest.mock import Mock

import pygame

from ui.home_screen import HomeScreen


class HomeScreenTests(unittest.TestCase):
    def test_clicking_play_opens_the_game_mode_screen_option(self):
        screen = HomeScreen.__new__(HomeScreen)
        screen.opcoes = ["JOGAR", "TESTAR NOTAS", "RANKING"]
        screen.botoes = [
            pygame.Rect(0, 0, 20, 20),
            pygame.Rect(30, 0, 20, 20),
            pygame.Rect(60, 0, 20, 20),
        ]
        screen.botao_selecionado = None
        screen.botao_tutorial = pygame.Rect(60, 60, 1, 1)
        screen.ao_escolher = Mock()
        evento = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=screen.botoes[0].center,
        )

        screen.handle_events([evento])

        screen.ao_escolher.assert_called_once_with("JOGAR")
        self.assertEqual(screen.botao_selecionado, 0)

    def test_clicking_tutorial_button_opens_tutorial(self):
        screen = HomeScreen.__new__(HomeScreen)
        screen.opcoes = ["JOGAR", "TESTAR NOTAS", "RANKING"]
        screen.botoes = [pygame.Rect(0, 0, 20, 20)]
        screen.botao_selecionado = None
        screen.botao_tutorial = pygame.Rect(60, 60, 20, 20)
        screen.ao_escolher = Mock()
        evento = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=screen.botao_tutorial.center,
        )

        screen.handle_events([evento])

        screen.ao_escolher.assert_called_once_with("TUTORIAL")


if __name__ == "__main__":
    unittest.main()
