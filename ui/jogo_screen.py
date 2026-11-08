from pathlib import Path

import pygame


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class GameScreen:
    def __init__(self, tela, ao_voltar):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.intervalo_x = 150
        self.intervalo = 150
        self.x_frames = []

        for numero in range(1, 3):
            caminho = ASSETS / "images" / "buttom" / "X" / f"X{numero}.png"
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            imagem = pygame.transform.smoothscale(imagem, (45, 45))
            self.x_frames.append(imagem)

        self.botao_voltar = self.x_frames[0].get_rect(
            topright=(1024 - 20, 20),
        )

        self.bordas = []
        for i in range(1, 5):
            nome = f"border{i}.png"
            caminho = ASSETS / "images" / "border" / nome
            img = pygame.image.load(str(caminho)).convert_alpha()
            img = pygame.transform.scale(
                img,
                self.tela.get_size(),
            )
            self.bordas.append(img)

    def handle_events(self, eventos):
        for evento in eventos:
            if (
                evento.type == pygame.MOUSEBUTTONDOWN
                and evento.button == 1
                and self.botao_voltar.collidepoint(evento.pos)
            ):
                self.ao_voltar()

    def update(self):
        pass

    def draw(self, tela):
        tela.fill((255, 255, 255))
        
        indice_borda = (pygame.time.get_ticks() // self.intervalo) % len(self.bordas)
        tela.blit(self.bordas[indice_borda], (0, 0))

        indice_x = (
            pygame.time.get_ticks() // self.intervalo_x
        ) % len(self.x_frames)
        imagem_x = self.x_frames[indice_x]
        self.botao_voltar = imagem_x.get_rect(
            topright=(tela.get_width() - 20, 20),
        )
        tela.blit(imagem_x, self.botao_voltar)
