from pathlib import Path

import pygame

from ui.ranking import salvar_pontuacao


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class GameOverScreen:
    def __init__(self, tela, pontuacao, ao_voltar):
        self.tela = tela
        self.pontuacao = pontuacao
        self.ao_voltar = ao_voltar
        self.nome = ""

        self.fonte_titulo = pygame.font.SysFont("impact", 48)
        self.fonte_texto = pygame.font.SysFont("impact", 30)
        self.fonte_botao = pygame.font.SysFont("impact", 34)

        largura, altura = self.tela.get_size()
        self.area_gato = pygame.Rect(0, 0, 300, 190)
        self.area_gato.center = (largura // 2, 355)
        self.caixa_nome = pygame.Rect(0, 0, 470, 52)
        self.caixa_nome.center = (largura // 2, 535)

        caminho_botao = ASSETS / "images" / "buttom" / "button.png"
        imagem_botao = pygame.image.load(str(caminho_botao)).convert_alpha()
        self.imagem_botao = pygame.transform.smoothscale(imagem_botao, (390, 90))
        self.botao_voltar = self.imagem_botao.get_rect(
            center=(largura // 2, altura - 85),
        )

        self.bordas = []
        for caminho in sorted((ASSETS / "images" / "border").glob("border*.png")):
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.bordas.append(
                pygame.transform.scale(imagem, self.tela.get_size()),
            )

        pygame.key.start_text_input()

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.TEXTINPUT:
                for caractere in evento.text:
                    if (
                        caractere.isprintable()
                        and caractere != "|"
                        and len(self.nome) < 24
                    ):
                        self.nome += caractere
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_BACKSPACE:
                self.nome = self.nome[:-1]
            elif (
                evento.type == pygame.MOUSEBUTTONDOWN
                and evento.button == 1
                and self.botao_voltar.collidepoint(evento.pos)
            ):
                self._voltar_ao_menu()
                return

    def update(self):
        pass

    def draw(self):
        self.tela.fill((255, 255, 255))

        indice_borda = (pygame.time.get_ticks() // 150) % len(self.bordas)
        self.tela.blit(self.bordas[indice_borda], (0, 0))

        titulo = self.fonte_titulo.render("FIM DE JOGO", True, (0, 0, 0))
        self.tela.blit(
            titulo,
            titulo.get_rect(center=(self.tela.get_width() // 2, 95)),
        )

        texto_pontuacao = self.fonte_texto.render(
            f"Pontuação: {self.pontuacao}",
            True,
            (0, 0, 0),
        )
        self.tela.blit(
            texto_pontuacao,
            texto_pontuacao.get_rect(center=(self.tela.get_width() // 2, 165)),
        )

        pygame.draw.rect(self.tela, (0, 0, 0), self.area_gato, width=3)
        indicacao_gato = self.fonte_texto.render(
            "Imagem do gato",
            True,
            (0, 0, 0),
        )
        self.tela.blit(
            indicacao_gato,
            indicacao_gato.get_rect(center=self.area_gato.center),
        )

        instrucao = self.fonte_texto.render(
            "Digite seu nome se quiser salvar no ranking",
            True,
            (0, 0, 0),
        )
        self.tela.blit(
            instrucao,
            instrucao.get_rect(center=(self.tela.get_width() // 2, 480)),
        )

        pygame.draw.rect(self.tela, (0, 0, 0), self.caixa_nome, width=2)
        texto_nome = self.fonte_texto.render(self.nome, True, (0, 0, 0))
        self.tela.blit(
            texto_nome,
            texto_nome.get_rect(
                midleft=(self.caixa_nome.left + 10, self.caixa_nome.centery),
            ),
        )

        self.tela.blit(self.imagem_botao, self.botao_voltar)
        texto_botao = self.fonte_botao.render("VOLTAR AO MENU", True, (0, 0, 0))
        self.tela.blit(
            texto_botao,
            texto_botao.get_rect(center=self.botao_voltar.center),
        )

    def _voltar_ao_menu(self):
        nome = self.nome.strip()
        if nome:
            salvar_pontuacao(nome, self.pontuacao)

        pygame.key.stop_text_input()
        self.ao_voltar()
