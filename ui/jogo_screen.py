from pathlib import Path
import random

import pygame

from backend.audio import NotePlayer


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class GameScreen:
    """Tela do jogo musical e controlador da sequência de notas."""

    DURACAO_NOTA = 1000
    PAUSA_ENTRE_NOTAS = 500
    NOTAS = ("DÓ", "RÉ", "MI", "FÁ", "SOL", "LÁ", "SI")
    TECLAS_NOTAS = {
        pygame.K_a: "DÓ",
        pygame.K_s: "RÉ",
        pygame.K_d: "MI",
        pygame.K_f: "FÁ",
        pygame.K_g: "SOL",
        pygame.K_h: "LÁ",
        pygame.K_j: "SI",
    }

    def __init__(self, tela, ao_voltar, ao_game_over):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.ao_game_over = ao_game_over
        self.audio = NotePlayer()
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
            (ASSETS / "images" / "border" / "cat guitar").glob("catg*.png")
        ):
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.gatos.append(pygame.transform.smoothscale(imagem, (400, 300)))

        self.botao_voltar = self.x_frames[0].get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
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

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.botao_perder.collidepoint(evento.pos):
                    self.ao_game_over(self.sequencias_acertadas)
                    return
                if self.botao_voltar.collidepoint(evento.pos):
                    self.ao_voltar()
                    return
            elif evento.type == pygame.KEYDOWN:
                nota = self.TECLAS_NOTAS.get(evento.key)
                if nota is not None:
                    self._receber_jogada(nota)

    def update(self):
        agora = pygame.time.get_ticks()
        tempo_decorrido = agora - self.inicio_etapa

        if self.etapa == "preparacao":
            if tempo_decorrido >= 5000:
                self._iniciar_reproducao(agora)
        elif self.etapa == "reproduzindo" and tempo_decorrido >= self.DURACAO_NOTA:
            if self.indice_reproducao < len(self.sequencia) - 1:
                self.etapa = "pausa_reproducao"
                self.inicio_etapa = agora
                self.nota_exibida = None
            else:
                self.etapa = "aguardando_jogada"
                self.inicio_etapa = agora
                self.nota_exibida = None
                self.mensagem = "SUA VEZ"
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
                self.etapa = "aguardando_jogada"
                self.inicio_etapa = agora
                self.nota_exibida = None
                self.mensagem = "SUA VEZ"
        elif (
            self.etapa == "aguardando_jogada"
            and tempo_decorrido
            >= (
                len(self.sequencia) * self.DURACAO_NOTA
                + (len(self.sequencia) - 1) * self.PAUSA_ENTRE_NOTAS
            )
        ):
            self._finalizar_jogada_simulada()

    def _receber_jogada(self, nota):
        if self.etapa != "aguardando_jogada":
            return

        self.audio.tocar(nota)
        nota_esperada = self.sequencia[self.jogada_atual]
        if nota != nota_esperada:
            self.etapa = "erro"
            self.mensagem = f"ERRO: ERA {nota_esperada}"
            return

        self.jogada_atual += 1
        if self.jogada_atual < len(self.sequencia):
            self.mensagem = "CERTO"
            return

        self._finalizar_jogada_simulada()

    def _finalizar_jogada_simulada(self):
        self.sequencias_acertadas += 1
        self.sequencia.append(random.choice(self.NOTAS))
        self.rodada += 1
        self.indice_reproducao = 0
        self.jogada_atual = 0
        self._iniciar_reproducao(pygame.time.get_ticks())

    def _iniciar_reproducao(self, agora):
        self.etapa = "reproduzindo"
        self.inicio_etapa = agora
        self._exibir_nota(self.sequencia[0])
        self.mensagem = "OUÇA"

    def _exibir_nota(self, nota):
        self.nota_exibida = nota
        self.audio.tocar(nota)

    def draw(self, tela):
        tela.fill((255, 255, 255))

        agora = pygame.time.get_ticks()
        indice_borda = (agora // self.intervalo) % len(self.bordas)
        tela.blit(self.bordas[indice_borda], (0, 0))

        indice_notas = (agora // self.intervalo) % len(self.bordas_notas)
        area = pygame.Rect(470, 245, 460, 370)
        moldura = self.bordas_notas[indice_notas]
        tela.blit(moldura, moldura.get_rect(center=area.center))

        self._desenhar_progresso(tela, agora)
        self._desenhar_status(tela)
        self._desenhar_gato(tela, agora)
        self._desenhar_area_notas(tela, agora)
        self._desenhar_ranking(tela)

        indice_x = (agora // self.intervalo_x) % len(self.x_frames)
        imagem_x = self.x_frames[indice_x]
        self.botao_voltar = imagem_x.get_rect(
            topright=(tela.get_width() - 20, 20),
        )
        tela.blit(imagem_x, self.botao_voltar)
        texto_perder = self.fonte_teste.render("perder o jogo", True, (0, 0, 0))
        tela.blit(texto_perder, self.botao_perder)

    def _desenhar_progresso(self, tela, agora):
        numero_preparacao = None
        if self.etapa == "preparacao":
            numero_preparacao = 5 - min(
                (agora - self.inicio_etapa) // 1000,
                4,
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
        tela.blit(gato, gato.get_rect(center=(245, 455)))

    def _desenhar_status(self, tela):
        status = self.fonte_status.render(self.mensagem, True, (0, 0, 0))
        tela.blit(status, status.get_rect(center=(700, 195)))

    def _desenhar_ranking(self, tela):
        ranking = self.fonte_ranking.render(
            f"SEQUÊNCIAS ACERTADAS: {self.sequencias_acertadas}",
            True,
            (220, 0, 0),
        )
        tela.blit(ranking, ranking.get_rect(center=(tela.get_width() // 2, 700)))

