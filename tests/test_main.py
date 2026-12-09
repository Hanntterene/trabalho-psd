import unittest
from unittest.mock import patch

import pygame

from main import _incluir_t_se_pressionado
from ui.home_screen import HomeScreen
from ui.jogo_screen import GameScreen


class RecordingKeyPollingTests(unittest.TestCase):
    def test_pressed_t_adds_a_game_key_event(self):
        game = GameScreen.__new__(GameScreen)
        eventos = []
        pressionadas = [False] * (pygame.K_t + 1)
        pressionadas[pygame.K_t] = True

        with patch(
            "main.pygame.key.get_pressed",
            return_value=pressionadas,
        ):
            _incluir_t_se_pressionado(game, eventos)

        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].type, pygame.KEYDOWN)
        self.assertEqual(eventos[0].key, pygame.K_t)

    def test_other_screens_do_not_receive_t_events(self):
        screen = HomeScreen.__new__(HomeScreen)
        eventos = []

        with patch("main.pygame.key.get_pressed") as get_pressed:
            _incluir_t_se_pressionado(screen, eventos)

        self.assertEqual(eventos, [])
        get_pressed.assert_not_called()


if __name__ == "__main__":
    unittest.main()
