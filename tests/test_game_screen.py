import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import pygame
from scipy.io import wavfile

from audio.analysis import AnalyzedNote
from audio.recorder import AudioRecorderError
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
        game.rodada = 1
        game.sequencias_acertadas = 0
        game.tentativas_nao_reconheciveis = 0
        game.modo_dificil = False
        game.gravacao_solicitada = False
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

    def keypress(self, key):
        return pygame.event.Event(pygame.KEYDOWN, key=key)

    def test_t_text_input_starts_recording(self):
        game = self.make_game()
        evento = pygame.event.Event(pygame.TEXTINPUT, text="T")

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200):
            game.handle_events([evento])

        self.assertEqual(game.etapa, "gravando")
        game.gravador.start.assert_called_once_with()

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

    def test_t_starts_recording(self):
        game = self.make_game()

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200):
            game.handle_events([self.keypress(pygame.K_t)])

        self.assertEqual(game.etapa, "gravando")
        self.assertEqual(game.mensagem, "GRAVANDO... TOQUE AS NOTAS")
        game.gravador.start.assert_called_once_with()

    def test_t_finishes_recording(self):
        game = self.make_game()
        game.etapa = "gravando"

        with patch.object(game, "_finalizar_gravacao") as finalizar:
            game.handle_events([self.keypress(pygame.K_t)])

        finalizar.assert_called_once_with()

    def test_backspace_does_not_start_recording(self):
        game = self.make_game()

        game.handle_events([self.keypress(pygame.K_BACKSPACE)])

        self.assertEqual(game.etapa, "aguardando_escolha")
        game.gravador.start.assert_not_called()

    def test_enter_replays_the_sequence(self):
        game = self.make_game()
        game.sequencia = ["DÓ", "RÉ"]
        game.indice_reproducao = 1

        with (
            patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            game.handle_events([self.keypress(pygame.K_RETURN)])

        self.assertEqual(game.etapa, "reproduzindo")
        self.assertEqual(game.indice_reproducao, 0)
        self.assertEqual(game.nota_exibida, "DÓ")
        game.audio.tocar.assert_called_once_with("DÓ")

    def test_t_during_playback_starts_recording_after_sequence(self):
        game = self.make_game()
        game.etapa = "reproduzindo"

        game.handle_events([self.keypress(pygame.K_t)])

        self.assertTrue(game.gravacao_solicitada)
        game.gravador.start.assert_not_called()

        game.etapa = "aguardando_escolha"
        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200):
            game.update()

        self.assertFalse(game.gravacao_solicitada)
        self.assertEqual(game.etapa, "gravando")
        game.gravador.start.assert_called_once_with()

    def test_long_error_status_stays_inside_the_screen(self):
        pygame.font.init()
        game = self.make_game()
        game.mensagem = (
            "Gravação não reconhecida: volume muito baixo ou silêncio "
            "— GRAVE NOVAMENTE (1/3)"
        )
        game.fonte_status = pygame.font.SysFont("impact", 42, bold=True)
        game.modo_dificil = False
        tela = pygame.Surface((1024, 768))
        tela.fill((255, 255, 255))

        game._desenhar_status(tela)

        pixels = pygame.surfarray.array3d(tela)
        x_posicoes = np.where(np.any(pixels < 128, axis=2))[0]
        self.assertGreaterEqual(x_posicoes.min(), 20)
        self.assertLess(x_posicoes.max(), tela.get_width() - 20)

    def test_finish_button_analyzes_recording_and_advances_on_match(self):
        game = self.make_game()
        game.etapa = "gravando"
        game.gravador.stop.return_value = Path("gravacao_jogo.wav")
        notes = [
            AnalyzedNote(0.0, 0.4, 261.63, "C", 0),
            AnalyzedNote(0.5, 0.9, 293.66, "D", 2),
        ]

        with (
            patch("ui.jogo_screen.wavfile.read", return_value=(
                44_100,
                np.zeros(100, dtype=np.int16),
            )),
            patch("ui.jogo_screen.analyze_audio", return_value=notes),
            patch("ui.jogo_screen.random.choice", return_value="MI"),
            patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200),
        ):
            game.handle_events([self.click(game.botao_terminar.center)])

        self.assertEqual(game.etapa, "reproduzindo")
        self.assertEqual(game.sequencia, ["DÓ", "RÉ", "MI"])
        self.assertEqual(game.sequencias_acertadas, 1)
        game.gravador.stop.assert_called_once_with()
        game.audio.tocar.assert_called_once_with("DÓ")

    def test_unrecognized_recording_can_be_retried_until_third_failure(self):
        game = self.make_game()
        game.etapa = "gravando"
        game.gravador.stop.return_value = Path("gravacao_jogo.wav")
        notes = [
            AnalyzedNote(0.0, 0.4, None, None, None),
            AnalyzedNote(0.5, 0.9, None, None, None),
        ]

        with (
            patch("ui.jogo_screen.wavfile.read", return_value=(
                44_100,
                np.zeros(100, dtype=np.int16),
            )),
            patch("ui.jogo_screen.analyze_audio", return_value=notes),
        ):
            game._finalizar_gravacao()
            self.assertEqual(game.etapa, "aguardando_escolha")
            self.assertEqual(game.tentativas_nao_reconheciveis, 1)
            game.etapa = "gravando"
            game._finalizar_gravacao()
            self.assertEqual(game.etapa, "aguardando_escolha")
            self.assertEqual(game.tentativas_nao_reconheciveis, 2)
            game.etapa = "gravando"
            game._finalizar_gravacao()

        self.assertEqual(game.etapa, "fim")
        game.ao_game_over.assert_called_once_with(
            0,
            ["DÓ", "RÉ"],
            None,
            "Nota não reconhecida: não foi possível identificar a altura",
        )

    def test_recognized_wrong_sequence_ends_the_game(self):
        game = self.make_game()
        game.etapa = "gravando"
        game.gravador.stop.return_value = Path("gravacao_jogo.wav")
        notes = [
            AnalyzedNote(0.0, 0.4, 261.63, "C", 0),
            AnalyzedNote(0.5, 0.9, 329.63, "E", 4),
        ]

        with (
            patch("ui.jogo_screen.wavfile.read", return_value=(
                44_100,
                np.zeros(100, dtype=np.int16),
            )),
            patch("ui.jogo_screen.analyze_audio", return_value=notes),
        ):
            game._finalizar_gravacao()

        self.assertEqual(game.etapa, "fim")
        game.ao_game_over.assert_called_once_with(
            0,
            ["DÓ", "RÉ"],
            ["DÓ", "MI"],
            None,
        )

    def test_too_short_recording_is_rejected_with_reason_and_retry(self):
        sample_rate = 44_100
        samples = (0.5 * np.sin(
            2 * np.pi * 440 * np.arange(2_000) / sample_rate
        ) * 32767).astype(np.int16)
        game = self.make_game()
        game.etapa = "gravando"

        with tempfile.TemporaryDirectory() as directory:
            recording = Path(directory) / "curta.wav"
            wavfile.write(recording, sample_rate, samples)
            game.gravador.stop.return_value = recording
            with contextlib.redirect_stdout(io.StringIO()):
                game._finalizar_gravacao()

        self.assertEqual(game.etapa, "aguardando_escolha")
        self.assertEqual(game.tentativas_nao_reconheciveis, 1)
        self.assertIn("curto demais", game.mensagem)
        self.assertIn("GRAVE NOVAMENTE", game.mensagem)
        game.ao_game_over.assert_not_called()

    def test_empty_capture_is_counted_as_unrecognized_and_can_be_retried(self):
        game = self.make_game()
        game.etapa = "gravando"
        game.gravador.stop.side_effect = AudioRecorderError(
            "A gravação não recebeu amostras de áudio."
        )

        with contextlib.redirect_stdout(io.StringIO()):
            game._finalizar_gravacao()

        self.assertEqual(game.etapa, "aguardando_escolha")
        self.assertEqual(game.tentativas_nao_reconheciveis, 1)
        self.assertIn("curta demais", game.mensagem)
        self.assertIn("GRAVE NOVAMENTE", game.mensagem)
        game.ao_game_over.assert_not_called()

    def test_quiet_recording_is_rejected_as_silence_with_retry(self):
        sample_rate = 44_100
        time_axis = np.arange(sample_rate // 2) / sample_rate
        samples = (0.01 * np.sin(2 * np.pi * 440 * time_axis) * 32767)
        game = self.make_game()
        game.etapa = "gravando"

        with tempfile.TemporaryDirectory() as directory:
            recording = Path(directory) / "silencio.wav"
            wavfile.write(recording, sample_rate, samples.astype(np.int16))
            game.gravador.stop.return_value = recording
            with contextlib.redirect_stdout(io.StringIO()):
                game._finalizar_gravacao()

        self.assertEqual(game.etapa, "aguardando_escolha")
        self.assertEqual(game.tentativas_nao_reconheciveis, 1)
        self.assertIn("volume muito baixo ou silêncio", game.mensagem)
        self.assertIn("GRAVE NOVAMENTE", game.mensagem)
        game.ao_game_over.assert_not_called()

    def test_pcm_recording_runs_through_real_analyzer_and_advances(self):
        sample_rate = 44_100
        parts = []
        for frequency, duration in ((261.63, 0.32), (0, 0.14), (293.66, 0.32)):
            time_axis = np.arange(round(sample_rate * duration)) / sample_rate
            samples = (
                np.zeros_like(time_axis)
                if frequency == 0
                else 0.5 * np.sin(2 * np.pi * frequency * time_axis)
            )
            parts.append(samples)

        with tempfile.TemporaryDirectory() as directory:
            recording = Path(directory) / "gravacao.wav"
            pcm16 = (np.concatenate(parts) * 32767).astype(np.int16)
            wavfile.write(recording, sample_rate, pcm16)

            game = self.make_game()
            game.etapa = "gravando"
            game.gravador.stop.return_value = recording
            with (
                patch("ui.jogo_screen.random.choice", return_value="MI"),
                patch("ui.jogo_screen.pygame.time.get_ticks", return_value=1200),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                game._finalizar_gravacao()

        self.assertEqual(game.etapa, "reproduzindo")
        self.assertEqual(game.sequencias_acertadas, 1)
        self.assertEqual(game.sequencia, ["DÓ", "RÉ", "MI"])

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

    def test_preparation_ends_after_three_seconds(self):
        game = self.make_game()
        game.etapa = "preparacao"
        game.inicio_etapa = 0

        with patch("ui.jogo_screen.pygame.time.get_ticks", return_value=2999):
            game.update()

        self.assertEqual(game.etapa, "preparacao")

        with (
            patch("ui.jogo_screen.pygame.time.get_ticks", return_value=3000),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            game.update()

        self.assertEqual(game.etapa, "reproduzindo")
        game.audio.tocar.assert_called_once_with("DÓ")

    def test_played_note_is_logged_with_the_game_mode(self):
        for modo_dificil, modo_nome in ((False, "fácil"), (True, "difícil")):
            game = GameScreen.__new__(GameScreen)
            game.modo_dificil = modo_dificil
            game.audio = Mock()

            with contextlib.redirect_stdout(io.StringIO()) as terminal:
                game._exibir_nota("DÓ")

            self.assertEqual(
                terminal.getvalue(),
                f"Nota tocada (jogo {modo_nome}): DÓ\n",
            )
            game.audio.tocar.assert_called_once_with("DÓ")

    def test_hard_mode_hides_the_displayed_note(self):
        game = GameScreen.__new__(GameScreen)
        game.modo_dificil = True
        game.nota_exibida = "DÓ"
        game.fonte_nota = Mock()
        tela = Mock()

        game._desenhar_area_notas(tela, 0)

        game.fonte_nota.render.assert_not_called()
        tela.blit.assert_not_called()

    def test_hard_mode_centers_the_cat(self):
        game = GameScreen.__new__(GameScreen)
        game.modo_dificil = True
        game.etapa = "reproduzindo"
        game.intervalo = 150
        game.gatos = [pygame.Surface((40, 30))]
        tela = Mock()
        tela.get_width.return_value = 1024

        game._desenhar_gato(tela, 0)

        area = tela.blit.call_args.args[1]
        self.assertEqual(area.center, (512, 400))


if __name__ == "__main__":
    unittest.main()
