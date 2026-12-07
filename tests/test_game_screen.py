import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pygame

from ui.jogo_screen import GameScreen


class GameScreenActionButtonTests(unittest.TestCase):
    def make_game(self):
        game = GameScreen.__new__(GameScreen)
        game.etapa = "aguardando_escolha"
        game.sequencia = ["DÓ", "RÉ"]
        game.indice_reproducao = 1
        game.inicio_etapa = 0
        game.nota_exibida = None
        game.jogada_atual = 1
        game.mensagem = "ESCOLHA UMA OPÇÃO"
        game.audio = Mock()
        game.gravador = Mock()
        game.botao_perder = pygame.Rect(0, 0, 10, 10)
        game.botao_voltar = pygame.Rect(20, 0, 10, 10)
        game.botao_ouvir = pygame.Rect(40, 0, 30, 20)
        game.botao_tocar = pygame.Rect(80, 0, 30, 20)
        game.botao_terminar = pygame.Rect(120, 0, 30, 20)
        game.ao_game_over = Mock()
        game.ao_voltar = Mock()
        return game

    def click(self, position):
        return pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=position,
        )

    def test_replay_button_replays_same_sequence_from_first_note(self):
        game = self.make_game()

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200):
            game.handle_events([self.click(game.botao_ouvir.center)])

        self.assertEqual(game.sequencia, ["DÓ", "RÉ"])
        self.assertEqual(game.etapa, "reproduzindo")
        self.assertEqual(game.indice_reproducao, 0)
        self.assertEqual(game.nota_exibida, "DÓ")
        game.audio.tocar.assert_called_once_with("DÓ")

    def test_play_button_starts_recording(self):
        game = self.make_game()

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200):
            game.handle_events([self.click(game.botao_tocar.center)])

        self.assertEqual(game.etapa, "gravando")
        self.assertEqual(game.mensagem, "GRAVANDO... TOQUE AS NOTAS")
        self.assertEqual(game.jogada_atual, 0)
        self.assertIsNone(game.nota_exibida)
        game.gravador.start.assert_called_once_with()

    def test_finish_button_stops_recording_and_returns_to_choices(self):
        game = self.make_game()
        game.etapa = "gravando"
        game.gravador.stop.return_value = Path("gravacao_jogo.wav")

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200):
            game.handle_events([self.click(game.botao_terminar.center)])

        self.assertEqual(game.etapa, "aguardando_escolha")
        self.assertEqual(game.mensagem, "GRAVAÇÃO SALVA")
        game.gravador.stop.assert_called_once_with()

    def test_back_button_cancels_active_recording(self):
        game = self.make_game()
        game.gravador.is_recording = True

        game.handle_events([self.click(game.botao_voltar.center)])

        game.gravador.cancel.assert_called_once_with()
        game.ao_voltar.assert_called_once_with()

    def test_waits_for_choice_after_sequence_playback(self):
        game = self.make_game()
        game.etapa = "reproduzindo"
        game.indice_reproducao = 1
        game.inicio_etapa = 0

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1000):
            game.update()

        self.assertEqual(game.etapa, "aguardando_escolha")
        self.assertEqual(game.mensagem, "ESCOLHA UMA OPÇÃO")
        self.assertIsNone(game.nota_exibida)


if __name__ == "__main__":
    unittest.main()
