import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import pygame

from ui.note_test_screen import NoteTestScreen


class NoteTestScreenTests(unittest.TestCase):
    def make_screen(self):
        screen = NoteTestScreen.__new__(NoteTestScreen)
        screen.tela = pygame.Surface((1024, 768))
        screen.ao_voltar = Mock()
        screen.audio = Mock()
        screen.audio.sons = {
            "DÓ": Mock(get_length=Mock(return_value=0.75)),
            "RÉ": Mock(get_length=Mock(return_value=0.75)),
        }
        screen.gravador = Mock()
        screen.etapa = "selecionando"
        screen.nota_esperada = None
        screen.mensagem = None
        screen.fim_audio = 0
        screen.intervalo = 150
        screen.botao_voltar = pygame.Rect(0, 0, 30, 30)
        screen.botoes = [
            pygame.Rect(100, 100, 50, 50),
            pygame.Rect(200, 100, 50, 50),
        ]
        screen.botao_acao = pygame.Rect(400, 400, 100, 50)
        return screen

    @staticmethod
    def click(position):
        return pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=position,
        )

    def test_plays_selected_note_before_enabling_player_turn(self):
        screen = self.make_screen()

        with patch("ui.note_test_screen.pygame.time.get_ticks", return_value=100):
            screen.handle_events([self.click(screen.botoes[1].center)])

        self.assertEqual(screen.etapa, "ouvindo")
        self.assertEqual(screen.nota_esperada, "RÉ")
        screen.audio.tocar.assert_called_once_with("RÉ")

        with patch("ui.note_test_screen.pygame.time.get_ticks", return_value=850):
            screen.update()

        self.assertEqual(screen.etapa, "aguardando_toque")

    def test_player_button_starts_recording(self):
        screen = self.make_screen()
        screen.etapa = "aguardando_toque"

        screen.handle_events([self.click(screen.botao_acao.center)])

        self.assertEqual(screen.etapa, "gravando")
        screen.gravador.start.assert_called_once_with()

    def test_finish_reports_detected_note_and_match(self):
        screen = self.make_screen()
        screen.etapa = "gravando"
        screen.nota_esperada = "RÉ"
        screen.gravador.stop.return_value = Path("gravacao_jogo.wav")
        detected_note = SimpleNamespace(note_name="D", frequency_hz=293.7)

        with (
            patch(
                "ui.note_test_screen.read",
                return_value=(44_100, np.zeros(100)),
            ),
            patch(
                "ui.note_test_screen.analyze_audio",
                return_value=[detected_note],
            ),
        ):
            screen.handle_events([self.click(screen.botao_acao.center)])

        self.assertEqual(screen.etapa, "resultado")
        self.assertEqual(screen.mensagem, "CORRETO: RÉ (293.7 HZ)")
        screen.gravador.stop.assert_called_once_with()

    def test_finish_reports_wrong_note_against_expected(self):
        screen = self.make_screen()
        screen.etapa = "gravando"
        screen.nota_esperada = "RÉ"
        screen.gravador.stop.return_value = Path("gravacao_jogo.wav")
        detected_note = SimpleNamespace(note_name="C", frequency_hz=261.7)

        with (
            patch(
                "ui.note_test_screen.read",
                return_value=(44_100, np.zeros(100)),
            ),
            patch(
                "ui.note_test_screen.analyze_audio",
                return_value=[detected_note],
            ),
        ):
            screen.handle_events([self.click(screen.botao_acao.center)])

        self.assertEqual(
            screen.mensagem,
            "ESPERADA RÉ; DETECTADA DÓ",
        )


if __name__ == "__main__":
    unittest.main()
