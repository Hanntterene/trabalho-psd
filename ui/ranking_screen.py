from pathlib import Path

import pygame

from ui.ranking import (
    MODO_DIFICIL,
    MODO_FACIL,
    carregar_pontuacoes,
)


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class RankingScreen:
    def __init__(self, tela, ao_voltar):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.intervalo = 150
        self.deslocamento_lista = 0
        self.modo = MODO_FACIL
        self.pontuacoes = carregar_pontuacoes(self.modo)

        self.fonte_titulo = pygame.font.SysFont("impact", 58)
        self.fonte_titulo.set_bold(True)
        self.fonte_pontuacao = pygame.font.SysFont("impact", 30)
        self.fonte_pontuacao.set_bold(True)
        self.fonte_modo = pygame.font.SysFont("impact", 25)
        self.fonte_modo.set_bold(True)

        self.bordas = []
        for caminho in sorted((ASSETS / "images" / "border").glob("border*.png")):
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.bordas.append(
                pygame.transform.scale(imagem, self.tela.get_size()),
            )

        self.x_frames = []
        for numero in range(1, 3):
            caminho = ASSETS / "images" / "buttom" / "X" / f"X{numero}.png"
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.x_frames.append(pygame.transform.smoothscale(imagem, (45, 45)))

        self.botao_voltar = self.x_frames[0].get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        caminho_botao = ASSETS / "images" / "buttom" / "button.png"
        imagem_botao = pygame.image.load(str(caminho_botao)).convert_alpha()
        self.imagem_botao_modo = pygame.transform.smoothscale(
            imagem_botao,
            (270, 58),
        )
        centro_x = self.tela.get_width() // 2
        self.botoes_modo = {
            MODO_FACIL: self.imagem_botao_modo.get_rect(
                center=(centro_x - 145, 150),
            ),
            MODO_DIFICIL: self.imagem_botao_modo.get_rect(
                center=(centro_x + 145, 150),
            ),
        }
        self.inicio_lista = 185
        self.altura_linha = 46
        self.linhas_visiveis = max(
            1,
            (self.tela.get_height() - self.inicio_lista - 70) // self.altura_linha,
        )
        self.x_nome = 190
        self.x_pontuacao = self.tela.get_width() - 190

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    for modo, botao in self.botoes_modo.items():
                        if botao.collidepoint(evento.pos):
                            self.modo = modo
                            self.pontuacoes = carregar_pontuacoes(modo)
                            self.deslocamento_lista = 0
                            break
                    else:
                        if self.botao_voltar.collidepoint(evento.pos):
                            self.ao_voltar()
                            return
                if evento.button == 4:
                    self._rolar(-1)
                elif evento.button == 5:
                    self._rolar(1)
            elif evento.type == pygame.MOUSEWHEEL:
                self._rolar(-evento.y)
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_DOWN:
                    self._rolar(1)
                elif evento.key == pygame.K_UP:
                    self._rolar(-1)

    def update(self):
        pass

    def draw(self):
        self.tela.fill((255, 255, 255))

        agora = pygame.time.get_ticks()
        indice_borda = (agora // self.intervalo) % len(self.bordas)
        self.tela.blit(self.bordas[indice_borda], (0, 0))

        indice_x = (agora // self.intervalo) % len(self.x_frames)
        imagem_x = self.x_frames[indice_x]
        self.botao_voltar = imagem_x.get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        self.tela.blit(imagem_x, self.botao_voltar)

        deslocamento_titulo = (-2, 0, 2)[(agora // self.intervalo) % 3]
        titulo = self.fonte_titulo.render("RANKING", True, (0, 0, 0))
        self.tela.blit(
            titulo,
            titulo.get_rect(
                center=(self.tela.get_width() // 2 + deslocamento_titulo, 82),
            ),
        )

        nomes_modos = {
            MODO_FACIL: "JOGO FÁCIL",
            MODO_DIFICIL: "JOGO DIFÍCIL",
        }
        for modo, botao in self.botoes_modo.items():
            self.tela.blit(self.imagem_botao_modo, botao)
            texto_modo = self.fonte_modo.render(
                nomes_modos[modo],
                True,
                (0, 0, 0),
            )
            deslocamento = self._deslocamento_modo(modo, agora)
            self.tela.blit(
                texto_modo,
                texto_modo.get_rect(
                    center=(botao.centerx + deslocamento, botao.centery),
                ),
            )

        for indice, (nome, pontuacao) in enumerate(
            self.pontuacoes[
                self.deslocamento_lista:self.deslocamento_lista + self.linhas_visiveis
            ],
        ):
            y = self.inicio_lista + indice * self.altura_linha
            texto_nome = self.fonte_pontuacao.render(nome, True, (0, 0, 0))
            texto_pontuacao = self.fonte_pontuacao.render(
                str(pontuacao),
                True,
                (0, 0, 0),
            )
            texto_pontos = self.fonte_pontuacao.render(".", True, (0, 0, 0))
            x_pontuacao = self.x_pontuacao - texto_pontuacao.get_width()
            espaco_pontos = x_pontuacao - self.x_nome - texto_nome.get_width()
            quantidade_pontos = max(
                0,
                espaco_pontos // max(1, texto_pontos.get_width()),
            )

            self.tela.blit(texto_nome, (self.x_nome, y))
            if quantidade_pontos:
                pontos = self.fonte_pontuacao.render(
                    "." * quantidade_pontos,
                    True,
                    (0, 0, 0),
                )
                self.tela.blit(
                    pontos,
                    (self.x_nome + texto_nome.get_width(), y),
                )
            self.tela.blit(texto_pontuacao, (x_pontuacao, y))

    def _rolar(self, quantidade):
        limite = max(0, len(self.pontuacoes) - self.linhas_visiveis)
        self.deslocamento_lista = max(
            0,
            min(self.deslocamento_lista + quantidade, limite),
        )

    def _deslocamento_modo(self, modo, agora):
        if modo != self.modo:
            return 0
        return (-2, 0, 2)[(agora // self.intervalo) % 3]
