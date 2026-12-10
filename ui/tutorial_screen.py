from pathlib import Path

import pygame


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class TutorialScreen:
    PARAGRAFOS = (
        "Escolha Jogo Fácil para ver as notas na tela ou Jogo Difícil para "
        "memorizar a sequência apenas pelo som.",
        "Ouça a sequência até o fim. Pressione Enter para ouvi-la novamente "
        "ou T para gravar sua resposta.",
        "Toque as notas na mesma ordem e finalize a gravação pelo botão "
        "TERMINEI. Também é possível usar os botões na tela.",
        "Cada sequência correta acrescenta uma nota e aumenta sua pontuação. "
        "Uma sequência incorreta encerra a partida.",
        "Se o microfone não reconhecer as notas, você poderá tentar novamente "
        "até três vezes.",
        "Aviso: o jogo não reconhece notas com frequência abaixo de 100 Hz.",
    )

    def __init__(self, tela, ao_voltar):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.intervalo = 150
        self.fonte_titulo = pygame.font.SysFont("impact", 58)
        self.fonte_titulo.set_bold(True)
        self.fonte_texto = pygame.font.SysFont("impact", 26)

        largura_maxima = self.tela.get_width() - 160
        self.linhas = []
        for paragrafo in self.PARAGRAFOS:
            self.linhas.extend(self._quebrar_linha(paragrafo, largura_maxima))
            self.linhas.append("")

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

    def _quebrar_linha(self, texto, largura_maxima):
        linhas = []
        linha_atual = ""
        for palavra in texto.split():
            candidata = f"{linha_atual} {palavra}".strip()
            if (
                linha_atual
                and self.fonte_texto.size(candidata)[0] > largura_maxima
            ):
                linhas.append(linha_atual)
                linha_atual = palavra
            else:
                linha_atual = candidata
        if linha_atual:
            linhas.append(linha_atual)
        return linhas

    def handle_events(self, eventos):
        for evento in eventos:
            if (
                evento.type == pygame.MOUSEBUTTONDOWN
                and evento.button == 1
                and self.botao_voltar.collidepoint(evento.pos)
            ):
                self.ao_voltar()
                return

    def update(self):
        pass

    def draw(self):
        self.tela.fill((255, 255, 255))

        agora = pygame.time.get_ticks()
        indice_borda = (agora // self.intervalo) % len(self.bordas)
        self.tela.blit(self.bordas[indice_borda], (0, 0))

        titulo = self.fonte_titulo.render("TUTORIAL", True, (0, 0, 0))
        self.tela.blit(
            titulo,
            titulo.get_rect(center=(self.tela.get_width() // 2, 90)),
        )

        y = 175
        altura_linha = self.fonte_texto.get_linesize() + 8
        for linha in self.linhas:
            if linha:
                texto = self.fonte_texto.render(linha, True, (0, 0, 0))
                self.tela.blit(texto, texto.get_rect(midleft=(80, y)))
                y += altura_linha
            else:
                y += 12

        indice_x = (agora // self.intervalo) % len(self.x_frames)
        self.botao_voltar = self.x_frames[indice_x].get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        self.tela.blit(self.x_frames[indice_x], self.botao_voltar)
