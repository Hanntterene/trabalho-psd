import unittest
from unittest.mock import patch

import pygame

from ui.ranking import MODO_DIFICIL, MODO_FACIL
from ui.ranking_screen import RankingScreen


class RankingScreenModeTests(unittest.TestCase):
    def test_only_the_selected_mode_text_shakes(self):
        screen = RankingScreen.__new__(RankingScreen)
        screen.modo = MODO_FACIL
        screen.intervalo = 150

        self.assertEqual(
            [screen._deslocamento_modo(MODO_FACIL, tempo) for tempo in (0, 150, 300)],
            [-2, 0, 2],
        )
        self.assertEqual(screen._deslocamento_modo(MODO_DIFICIL, 0), 0)

    def test_selecting_difficult_mode_loads_its_ranking(self):
        screen = RankingScreen.__new__(RankingScreen)
        screen.botoes_modo = {
            MODO_FACIL: pygame.Rect(0, 0, 20, 20),
            MODO_DIFICIL: pygame.Rect(40, 0, 20, 20),
        }
        screen.botao_voltar = pygame.Rect(80, 0, 20, 20)
        screen.modo = MODO_FACIL
        screen.pontuacoes = []
        screen.deslocamento_lista = 3
        evento = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=screen.botoes_modo[MODO_DIFICIL].center,
        )

        with patch(
            "ui.ranking_screen.carregar_pontuacoes",
            return_value=[("Ana", 5)],
        ) as carregar:
            screen.handle_events([evento])

        self.assertEqual(screen.modo, MODO_DIFICIL)
        self.assertEqual(screen.pontuacoes, [("Ana", 5)])
        self.assertEqual(screen.deslocamento_lista, 0)
        carregar.assert_called_once_with(MODO_DIFICIL)


if __name__ == "__main__":
    unittest.main()
