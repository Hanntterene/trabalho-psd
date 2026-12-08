from pathlib import Path

import pygame


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class GameModeScreen:
    def __init__(self, tela, ao_escolher, ao_voltar):
        self.tela = tela
        self.ao_escolher = ao_escolher
        self.ao_voltar = ao_voltar
        self.intervalo = 150
        self.opcoes = (
            ("JOGO FÁCIL", "facil"),
            ("JOGO DIFÍCIL", "dificil"),
        )
        self.botao_selecionado = None

        self.fonte_titulo = pygame.font.SysFont("impact", 58)
        self.fonte_titulo.set_bold(True)
        self.fonte_botoes = pygame.font.SysFont("impact", 38)

        caminho_botao = ASSETS / "images" / "buttom" / "button.png"
        imagem_botao = pygame.image.load(str(caminho_botao)).convert_alpha()
        self.imagem_botao = pygame.transform.smoothscale(
            imagem_botao,
            (390, 110),
        )
        x_botao = self.tela.get_width() // 2 - self.imagem_botao.get_width() // 2
        self.botoes = [
            self.imagem_botao.get_rect(
                topleft=(x_botao, 300 + indice * 140),
            )
            for indice in range(len(self.opcoes))
        ]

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

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.MOUSEMOTION:
                self.botao_selecionado = next(
                    (
                        indice
                        for indice, botao in enumerate(self.botoes)
                        if botao.collidepoint(evento.pos)
                    ),
                    None,
                )
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.botao_voltar.collidepoint(evento.pos):
                    self.ao_voltar()
                    return
                for indice, botao in enumerate(self.botoes):
                    if botao.collidepoint(evento.pos):
                        self.ao_escolher(self.opcoes[indice][1])
                        return

    def update(self):
        pass

    def draw(self):
        self.tela.fill((255, 255, 255))

        agora = pygame.time.get_ticks()
        indice_borda = (agora // self.intervalo) % len(self.bordas)
        self.tela.blit(self.bordas[indice_borda], (0, 0))

        titulo = self.fonte_titulo.render("ESCOLHA A DIFICULDADE", True, (0, 0, 0))
        self.tela.blit(
            titulo,
            titulo.get_rect(center=(self.tela.get_width() // 2, 150)),
        )

        for indice, (rotulo, _) in enumerate(self.opcoes):
            botao = self.botoes[indice]
            self.tela.blit(self.imagem_botao, botao)
            texto = self.fonte_botoes.render(rotulo, True, (0, 0, 0))
            deslocamento = (
                (-2, 0, 2)[(agora // self.intervalo) % 3]
                if indice == self.botao_selecionado
                else 0
            )
            self.tela.blit(
                texto,
                texto.get_rect(
                    center=(botao.centerx + deslocamento, botao.centery),
                ),
            )

            if indice == self.botao_selecionado:
                indice_x = (agora // self.intervalo) % len(self.x_frames)
                marca = self.x_frames[indice_x].get_rect(
                    midright=(botao.left + 70, botao.centery),
                )
                self.tela.blit(self.x_frames[indice_x], marca)

        indice_x = (agora // self.intervalo) % len(self.x_frames)
        self.botao_voltar = self.x_frames[indice_x].get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        self.tela.blit(self.x_frames[indice_x], self.botao_voltar)
