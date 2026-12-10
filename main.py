import sys

import pygame

from ui.jogo_screen import GameScreen
from ui.game_over_screen import GameOverScreen
from ui.game_mode_screen import GameModeScreen
from ui.home_screen import HomeScreen
from ui.note_test_screen import NoteTestScreen
from ui.ranking_screen import RankingScreen
from ui.tutorial_screen import TutorialScreen


def _incluir_t_se_pressionado(tela_atual, eventos):
    if not isinstance(tela_atual, GameScreen):
        return

    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_t]:
        eventos.append(
            pygame.event.Event(
                pygame.KEYDOWN,
                key=pygame.K_t,
                unicode="t",
            ),
        )


def main():
    pygame.init()
    tela = pygame.display.set_mode((1024, 768))
    pygame.display.set_caption("MeowBeat")
    relogio = pygame.time.Clock()

    tela_atual = None

    def abrir_tela(opcao):
        nonlocal tela_atual
        if opcao == "JOGAR":
            tela_atual = GameModeScreen(
                tela,
                abrir_jogo,
                voltar_para_home,
            )
        elif opcao == "RANKING":
            tela_atual = RankingScreen(tela, voltar_para_home)
        elif opcao == "TESTAR NOTAS":
            tela_atual = NoteTestScreen(tela, voltar_para_home)
        elif opcao == "TUTORIAL":
            tela_atual = TutorialScreen(tela, voltar_para_home)

    def abrir_jogo(modo):
        nonlocal tela_atual
        tela_atual = GameScreen(
            tela,
            lambda: voltar_para_home(),
            lambda pontuacao, esperada, tocada, motivo_fim=None: abrir_game_over(
                pontuacao,
                modo,
                esperada,
                tocada,
                motivo_fim,
            ),
            modo=modo,
        )

    def abrir_game_over(
        pontuacao,
        modo="facil",
        sequencia_esperada=None,
        sequencia_tocada=None,
        motivo_fim=None,
    ):
        nonlocal tela_atual
        tela_atual = GameOverScreen(
            tela,
            pontuacao,
            voltar_para_home,
            modo=modo,
            sequencia_esperada=sequencia_esperada,
            sequencia_tocada=sequencia_tocada,
            motivo_fim=motivo_fim,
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
                if isinstance(tela_atual, NoteTestScreen):
                    tela_atual.cancel_capture()
                elif isinstance(tela_atual, GameScreen):
                    tela_atual.cancel_capture()
                rodando = False
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                if isinstance(tela_atual, GameScreen):
                    tela_atual.cancel_capture()
                    tela_atual = HomeScreen(tela, abrir_tela)
                elif isinstance(tela_atual, GameOverScreen):
                    pygame.key.stop_text_input()
                    tela_atual = HomeScreen(tela, abrir_tela)
                elif isinstance(tela_atual, GameModeScreen):
                    tela_atual = HomeScreen(tela, abrir_tela)
                elif isinstance(tela_atual, TutorialScreen):
                    tela_atual = HomeScreen(tela, abrir_tela)
                elif isinstance(tela_atual, RankingScreen):
                    tela_atual = HomeScreen(tela, abrir_tela)
                elif isinstance(tela_atual, NoteTestScreen):
                    tela_atual.cancel_capture()
                    tela_atual = HomeScreen(tela, abrir_tela)
                else:
                    rodando = False

        _incluir_t_se_pressionado(tela_atual, eventos)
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
