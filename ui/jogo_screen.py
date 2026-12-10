from pathlib import Path
import random

import numpy as np
import pygame
from scipy.io import wavfile

from audio.analysis import analyze_audio, is_silent_audio
from audio.recorder import AudioRecorder, AudioRecorderError
from backend.notes import NotePlayer


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class GameScreen:
    """Tela do jogo musical e controlador da sequência de notas."""

    DURACAO_PREPARACAO = 3000
    DURACAO_NOTA = 1000
    PAUSA_ENTRE_NOTAS = 500
    TEXTO_BOTAO_OUVIR = "OUVIR NOVAMENTE"
    TEXTO_BOTAO_TOCAR = "TOCAR AGORA"
    TEXTO_BOTAO_FINALIZAR = "TERMINEI"
    NOTAS = ("DÓ", "RÉ", "MI", "FÁ", "SOL", "LÁ", "SI")
    NOTAS_POR_CLASSE = {
        "C": "DÓ",
        "C#": "DÓ#",
        "D": "RÉ",
        "D#": "RÉ#",
        "E": "MI",
        "F": "FÁ",
        "F#": "FÁ#",
        "G": "SOL",
        "G#": "SOL#",
        "A": "LÁ",
        "A#": "LÁ#",
        "B": "SI",
    }
    MAX_TENTATIVAS_NAO_RECONHECIVEIS = 3

    def __init__(self, tela, ao_voltar, ao_game_over, modo="facil"):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.ao_game_over = ao_game_over
        self.modo = modo
        self.modo_dificil = modo == "dificil"
        self.audio = NotePlayer()
        self.gravador = AudioRecorder()
        self.intervalo_x = 150
        self.intervalo = 150
        self.x_frames = []
        self.gatos = []
        self.bordas = []
        self.bordas_notas = []

        self._carregar_imagens()
        self._inicializar_sequencia()

    def _carregar_imagens(self):
        for numero in range(1, 3):
            caminho = ASSETS / "images" / "buttom" / "X" / f"X{numero}.png"
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.x_frames.append(pygame.transform.smoothscale(imagem, (45, 45)))

        for pasta, prefixo, destino in (
            ("border", "border", self.bordas),
            ("border_notas", "bordern", self.bordas_notas),
        ):
            caminhos = sorted((ASSETS / "images" / pasta).glob(f"{prefixo}*.png"))
            for caminho in caminhos:
                imagem = pygame.image.load(str(caminho)).convert_alpha()
                tamanho = (
                    self.tela.get_size()
                    if pasta == "border"
                    else (460, 378)
                )
                destino.append(pygame.transform.scale(imagem, tamanho))

        for caminho in sorted(
            (ASSETS / "images" / "cat guitar").glob("catg*.jpg")
        ):
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.gatos.append(pygame.transform.smoothscale(imagem, (400, 300)))

        self.botao_voltar = self.x_frames[0].get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        caminho_botao = ASSETS / "images" / "buttom" / "button.png"
        imagem_botao = pygame.image.load(str(caminho_botao)).convert_alpha()
        self.img_botao_acao = pygame.transform.smoothscale(
            imagem_botao,
            (205, 58),
        )
        self.fonte_botao_acao = pygame.font.SysFont("impact", 18)
        self.fonte_botao_acao.set_bold(True)
        centro_x = self.tela.get_width() // 2
        if self.modo_dificil:
            self.botao_ouvir = self.img_botao_acao.get_rect(
                center=(centro_x - 110, 620),
            )
            self.botao_tocar = self.img_botao_acao.get_rect(
                center=(centro_x + 110, 620),
            )
            self.botao_terminar = self.img_botao_acao.get_rect(
                center=(centro_x, 620),
            )
        else:
            self.botao_ouvir = self.img_botao_acao.get_rect(center=(590, 650))
            self.botao_tocar = self.img_botao_acao.get_rect(center=(810, 650))
            self.botao_terminar = self.img_botao_acao.get_rect(center=(700, 650))
        self.fonte_teste = pygame.font.SysFont("impact", 24)
        self.botao_perder = self.fonte_teste.render(
            "perder o jogo",
            True,
            (0, 0, 0),
        ).get_rect(topleft=(20, 20))

    def _inicializar_sequencia(self):
        self.fonte_titulo = pygame.font.SysFont("impact", 58)
        self.fonte_titulo.set_bold(True)
        self.fonte_nota = pygame.font.SysFont("impact", 82)
        self.fonte_nota.set_bold(True)
        self.fonte_status = pygame.font.SysFont("impact", 42)
        self.fonte_status.set_bold(True)
        self.fonte_ranking = pygame.font.SysFont("impact", 32)
        self.fonte_ranking.set_bold(True)

        self.sequencia = [random.choice(self.NOTAS)]
        self.indice_reproducao = 0
        self.etapa = "preparacao"
        self.inicio_etapa = pygame.time.get_ticks()
        self.nota_exibida = None
        self.mensagem = "PREPARE-SE"
        self.jogada_atual = 0
        self.rodada = 1
        self.sequencias_acertadas = 0
        self.tentativas_nao_reconheciveis = 0
        self.gravacao_solicitada = False

    def handle_events(self, eventos):
        for evento in eventos:
            tecla_gravacao = (
                evento.type == pygame.KEYDOWN
                and (
                    evento.key == pygame.K_t
                    or getattr(evento, "unicode", "").casefold() == "t"
                )
            ) or (
                evento.type == pygame.TEXTINPUT
                and getattr(evento, "text", "").casefold() == "t"
            )
            if tecla_gravacao:
                if self.etapa == "gravando":
                    self._finalizar_gravacao()
                elif self.etapa == "aguardando_escolha":
                    self._iniciar_jogada(pygame.time.get_ticks())
                elif self.etapa in (
                    "preparacao",
                    "reproduzindo",
                    "pausa_reproducao",
                ):
                    self.gravacao_solicitada = True
                return

            if evento.type == pygame.KEYDOWN:
                if (
                    self.etapa == "aguardando_escolha"
                    and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                ):
                    self._iniciar_reproducao(pygame.time.get_ticks())
                    return

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.botao_perder.collidepoint(evento.pos):
                    self.cancel_capture()
                    self._encerrar_jogo()
                    return
                if self.botao_voltar.collidepoint(evento.pos):
                    self.cancel_capture()
                    self.ao_voltar()
                    return
                if self.etapa == "aguardando_escolha":
                    agora = pygame.time.get_ticks()
                    if self.botao_ouvir.collidepoint(evento.pos):
                        self._iniciar_reproducao(agora)
                        return
                    if self.botao_tocar.collidepoint(evento.pos):
                        self._iniciar_jogada(agora)
                        return
                elif (
                    self.etapa == "gravando"
                    and self.botao_terminar.collidepoint(evento.pos)
                ):
                    self._finalizar_gravacao()
                    return

    def update(self):
        agora = pygame.time.get_ticks()
        tempo_decorrido = agora - self.inicio_etapa

        if self.etapa == "preparacao":
            if tempo_decorrido >= self.DURACAO_PREPARACAO:
                self._iniciar_reproducao(agora)
        elif self.etapa == "reproduzindo" and tempo_decorrido >= self.DURACAO_NOTA:
            if self.indice_reproducao < len(self.sequencia) - 1:
                self.etapa = "pausa_reproducao"
                self.inicio_etapa = agora
                self.nota_exibida = None
            else:
                self.etapa = "aguardando_escolha"
                self.inicio_etapa = agora
                self.nota_exibida = None
                self.mensagem = "ESCOLHA UMA OPÇÃO"
        elif (
            self.etapa == "pausa_reproducao"
            and tempo_decorrido >= self.PAUSA_ENTRE_NOTAS
        ):
            self.indice_reproducao += 1
            if self.indice_reproducao < len(self.sequencia):
                self.etapa = "reproduzindo"
                self._exibir_nota(self.sequencia[self.indice_reproducao])
                self.inicio_etapa = agora
            else:
                self.etapa = "aguardando_escolha"
                self.inicio_etapa = agora
                self.nota_exibida = None
                self.mensagem = "ESCOLHA UMA OPÇÃO"

        if self.gravacao_solicitada and self.etapa == "aguardando_escolha":
            self._iniciar_jogada(agora)

    def _avancar_rodada(self):
        self.sequencias_acertadas += 1
        self.sequencia.append(random.choice(self.NOTAS))
        self.rodada += 1
        self.indice_reproducao = 0
        self.jogada_atual = 0
        self.tentativas_nao_reconheciveis = 0
        self._iniciar_reproducao(pygame.time.get_ticks())

    def _iniciar_reproducao(self, agora):
        self.etapa = "reproduzindo"
        self.indice_reproducao = 0
        self.inicio_etapa = agora
        self._exibir_nota(self.sequencia[0])
        self.mensagem = "OUÇA"

    def _iniciar_jogada(self, agora):
        self.gravacao_solicitada = False
        try:
            self.gravador.start()
        except AudioRecorderError as error:
            self.mensagem = "MICROFONE INDISPONÍVEL"
            print(f"Erro ao iniciar gravação: {error}")
            return

        self.etapa = "gravando"
        self.inicio_etapa = agora
        self.indice_reproducao = 0
        self.jogada_atual = 0
        self.nota_exibida = None
        self.mensagem = "GRAVANDO... TOQUE AS NOTAS"

    def _finalizar_gravacao(self):
        try:
            arquivo = self.gravador.stop()
        except AudioRecorderError as error:
            self.etapa = "aguardando_escolha"
            print(f"Erro ao finalizar gravação: {error}")
            if "não recebeu amostras" in str(error).lower():
                self._registrar_tentativa_nao_reconhecivel(
                    "Gravação não reconhecida: curta demais"
                )
            else:
                self.mensagem = "FALHA NA GRAVAÇÃO — TENTE NOVAMENTE"
            return

        self.etapa = "aguardando_escolha"
        self.inicio_etapa = pygame.time.get_ticks()
        print(f"Gravação salva em: {arquivo}")

        try:
            sample_rate, recorded_samples = wavfile.read(arquivo)
            if recorded_samples.ndim != 1:
                raise ValueError("A gravação não está em mono.")
            if not np.issubdtype(recorded_samples.dtype, np.integer):
                raise ValueError("A gravação não está em PCM inteiro.")

            samples = recorded_samples.astype(np.float32)
            integer_info = np.iinfo(recorded_samples.dtype)
            samples /= float(
                max(abs(integer_info.min), integer_info.max)
            )
            notes = analyze_audio(samples, sample_rate)
        except (OSError, ValueError) as error:
            self._registrar_tentativa_nao_reconhecivel(
                "Gravação não reconhecida: arquivo de áudio inválido"
            )
            print(f"Não foi possível analisar a gravação: {error}")
            return

        if not self._sequencia_foi_reconhecida(notes):
            self._registrar_tentativa_nao_reconhecivel(
                self._obter_motivo_nao_reconhecimento(
                    samples,
                    sample_rate,
                    notes,
                )
            )
            return

        sequencia_tocada = [
            self.NOTAS_POR_CLASSE[note.note_name] for note in notes
        ]
        print(f"Sequência reconhecida: {sequencia_tocada}")
        if sequencia_tocada != self.sequencia:
            self.mensagem = "SEQUÊNCIA INCORRETA"
            self._encerrar_jogo(sequencia_tocada)
            return

        self.mensagem = "SEQUÊNCIA CORRETA"
        self._avancar_rodada()

    def _sequencia_foi_reconhecida(self, notes):
        if len(notes) != len(self.sequencia):
            return False
        return all(
            note.frequency_hz is not None
            and note.note_name in self.NOTAS_POR_CLASSE
            for note in notes
        )

    def _obter_motivo_nao_reconhecimento(self, samples, sample_rate, notes):
        for note in notes:
            if note.recognition_error:
                return note.recognition_error

        if not notes:
            if len(samples) / sample_rate < 0.07:
                return "Gravação não reconhecida: curta demais"
            if is_silent_audio(samples, sample_rate):
                return "Gravação não reconhecida: volume muito baixo ou silêncio"
            return "Nota não reconhecida: nenhum som detectado"

        if len(notes) != len(self.sequencia):
            return (
                "Nota não reconhecida: quantidade incorreta "
                f"(esperadas {len(self.sequencia)}, detectadas {len(notes)})"
            )
        return "Nota não reconhecida: não foi possível identificar a altura"

    def _registrar_tentativa_nao_reconhecivel(self, motivo):
        self.tentativas_nao_reconheciveis += 1
        if (
            self.tentativas_nao_reconheciveis
            >= self.MAX_TENTATIVAS_NAO_RECONHECIVEIS
        ):
            self.mensagem = "FIM DE JOGO"
            self._encerrar_jogo(motivo_fim=motivo)
            return

        self.mensagem = (
            f"{motivo} — GRAVE NOVAMENTE "
            f"({self.tentativas_nao_reconheciveis}/"
            f"{self.MAX_TENTATIVAS_NAO_RECONHECIVEIS})"
        )

    def _encerrar_jogo(self, sequencia_tocada=None, motivo_fim=None):
        self.etapa = "fim"
        self.gravacao_solicitada = False
        self.ao_game_over(
            self.sequencias_acertadas,
            self.sequencia.copy(),
            sequencia_tocada,
            motivo_fim,
        )

    def cancel_capture(self):
        self.gravador.cancel()

    def _exibir_nota(self, nota):
        self.nota_exibida = nota
        nome_modo = "difícil" if self.modo_dificil else "fácil"
        print(f"Nota tocada (jogo {nome_modo}): {nota}")
        self.audio.tocar(nota)

    def draw(self, tela):
        tela.fill((255, 255, 255))

        agora = pygame.time.get_ticks()
        indice_borda = (agora // self.intervalo) % len(self.bordas)
        tela.blit(self.bordas[indice_borda], (0, 0))

        if not self.modo_dificil:
            indice_notas = (agora // self.intervalo) % len(self.bordas_notas)
            area = pygame.Rect(470, 245, 460, 370)
            moldura = self.bordas_notas[indice_notas]
            tela.blit(moldura, moldura.get_rect(center=area.center))

        self._desenhar_progresso(tela, agora)
        self._desenhar_status(tela)
        self._desenhar_gato(tela, agora)
        self._desenhar_area_notas(tela, agora)
        self._desenhar_ranking(tela)
        self._desenhar_botoes_acao(tela)

        indice_x = (agora // self.intervalo_x) % len(self.x_frames)
        imagem_x = self.x_frames[indice_x]
        self.botao_voltar = imagem_x.get_rect(
            topright=(tela.get_width() - 20, 20),
        )
        tela.blit(imagem_x, self.botao_voltar)
        texto_perder = self.fonte_teste.render("perder o jogo", True, (0, 0, 0))
        tela.blit(texto_perder, self.botao_perder)

    def _desenhar_botoes_acao(self, tela):
        if self.etapa == "gravando":
            botoes = ((self.botao_terminar, self.TEXTO_BOTAO_FINALIZAR),)
        elif self.etapa == "aguardando_escolha":
            botoes = (
                (self.botao_ouvir, self.TEXTO_BOTAO_OUVIR),
                (self.botao_tocar, self.TEXTO_BOTAO_TOCAR),
            )
        else:
            return

        for botao, texto in botoes:
            tela.blit(self.img_botao_acao, botao)
            imagem_texto = self.fonte_botao_acao.render(
                texto,
                True,
                (0, 0, 0),
            )
            tela.blit(imagem_texto, imagem_texto.get_rect(center=botao.center))

    def _desenhar_progresso(self, tela, agora):
        numero_preparacao = None
        if self.etapa == "preparacao":
            numero_preparacao = 3 - min(
                (agora - self.inicio_etapa) // 1000,
                2,
            )

        numero_atual = numero_preparacao or min(self.rodada, 5)
        deslocamento = (-2, 0, 2)[(agora // 150) % 3]
        imagem = self.fonte_titulo.render(str(numero_atual), True, (0, 0, 0))
        tela.blit(
            imagem,
            imagem.get_rect(
                center=(tela.get_width() // 2 + deslocamento, 82)
            ),
        )

    def _desenhar_area_notas(self, tela, agora):
        if self.modo_dificil:
            return

        area = pygame.Rect(470, 245, 460, 370)

        if self.nota_exibida is not None:
            nota = self.fonte_nota.render(self.nota_exibida, True, (0, 0, 0))
            deslocamento = (-3, 0, 3)[(agora // 150) % 3]
            tela.blit(
                nota,
                nota.get_rect(center=(area.centerx + deslocamento, area.centery + 25)),
            )

    def _desenhar_gato(self, tela, agora):
        if self.etapa in ("reproduzindo", "pausa_reproducao"):
            indice = (agora // self.intervalo) % len(self.gatos)
        else:
            indice = 0
        gato = self.gatos[indice]
        centro = (
            (tela.get_width() // 2, 400)
            if self.modo_dificil
            else (245, 455)
        )
        tela.blit(gato, gato.get_rect(center=centro))

    def _desenhar_status(self, tela):
        mensagem = (
            "GRAVAÇÃO APÓS A SEQUÊNCIA"
            if self.gravacao_solicitada
            else self.mensagem
        )
        fonte = self.fonte_status
        centro_x = tela.get_width() // 2 if self.modo_dificil else 700
        if not self.modo_dificil:
            largura_painel = 2 * max(
                0,
                min(centro_x - 20, tela.get_width() - 20 - centro_x),
            )
            if fonte.size(mensagem)[0] > largura_painel:
                centro_x = tela.get_width() // 2

        largura_maxima = tela.get_width() - 40
        tamanho_fonte = fonte.get_height()
        while fonte.size(mensagem)[0] > largura_maxima and tamanho_fonte > 18:
            tamanho_fonte -= 2
            fonte = pygame.font.SysFont("impact", tamanho_fonte, bold=True)
        status = fonte.render(mensagem, True, (0, 0, 0))
        tela.blit(status, status.get_rect(center=(centro_x, 195)))

    def _desenhar_ranking(self, tela):
        ranking = self.fonte_ranking.render(
            f"SEQUÊNCIAS ACERTADAS: {self.sequencias_acertadas}",
            True,
            (220, 0, 0),
        )
        tela.blit(ranking, ranking.get_rect(center=(tela.get_width() // 2, 700)))

