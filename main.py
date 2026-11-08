import sys

import pygame

from ui.jogo_screen import GameScreen
from ui.home_screen import HomeScreen


def main():
    pygame.init()
    tela = pygame.display.set_mode((1024, 768))
    pygame.display.set_caption("MeowBeat")
    relogio = pygame.time.Clock()

    tela_atual = None

    def abrir_tela(opcao):
        nonlocal tela_atual
        if opcao == "JOGAR":
            tela_atual = GameScreen(
                tela,
                lambda: voltar_para_home(),
            )

    def voltar_para_home():
        nonlocal tela_atual
        tela_atual = HomeScreen(tela, abrir_tela)

    tela_atual = HomeScreen(tela, abrir_tela)
    rodando = True

    while rodando:
        eventos = pygame.event.get()
        for evento in eventos:
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                if isinstance(tela_atual, GameScreen):
                    tela_atual = HomeScreen(tela, abrir_tela)
                else:
                    rodando = False

        tela_atual.handle_events(eventos)
        tela_atual.update()
        if isinstance(tela_atual, GameScreen):
            tela_atual.draw(tela)
        else:
            tela_atual.draw()

        pygame.display.flip()
        relogio.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
