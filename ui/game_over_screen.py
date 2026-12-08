from pathlib import Path

import pygame

from ui.ranking import salvar_pontuacao


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class GameOverScreen:
    def __init__(
        self,
        tela,
        pontuacao,
        ao_voltar,
        modo="facil",
        sequencia_esperada=None,
        sequencia_tocada=None,
        motivo_fim=None,
    ):
        self.tela = tela
        self.pontuacao = pontuacao
        self.ao_voltar = ao_voltar
        self.modo = modo
        self.sequencia_esperada = sequencia_esperada or []
        self.sequencia_tocada = sequencia_tocada
        self.motivo_fim = motivo_fim
        self.nome = ""

        self.fonte_titulo = pygame.font.SysFont("impact", 48)
        self.fonte_texto = pygame.font.SysFont("impact", 30)
        self.fonte_sequencia = pygame.font.SysFont("impact", 24)
        self.fonte_botao = pygame.font.SysFont("impact", 34)

        largura, altura = self.tela.get_size()
        self.area_gato = pygame.Rect(0, 0, 450, 250)
        self.area_gato.center = (largura // 2, 365)
        self.texto_sequencia_esperada = self._criar_texto_sequencia(
            "Esperada",
            self.sequencia_esperada,
        )
        self.texto_sequencia_tocada = self._criar_texto_sequencia(
            "Tocada",
            self.sequencia_tocada,
        )
        caminho_gato = ASSETS / "images" / "gato_perdeu" / "gatoloser.webp"
        imagem_gato = pygame.image.load(str(caminho_gato)).convert_alpha()
        tamanho_gato = imagem_gato.get_rect().fit(self.area_gato)
        self.imagem_gato = pygame.transform.smoothscale(
            imagem_gato,
            tamanho_gato.size,
        )
        self.area_imagem_gato = self.imagem_gato.get_rect(
            center=self.area_gato.center,
        )
        self.caixa_nome = pygame.Rect(0, 0, 470, 52)
        self.caixa_nome.center = (largura // 2, 550)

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
            titulo.get_rect(center=(self.tela.get_width() // 2, 60)),
        )

        texto_pontuacao = self.fonte_texto.render(
            f"Pontuação: {self.pontuacao}",
            True,
            (0, 0, 0),
        )
        self.tela.blit(
            texto_pontuacao,
            texto_pontuacao.get_rect(center=(self.tela.get_width() // 2, 120)),
        )
        self.tela.blit(
            self.texto_sequencia_esperada,
            self.texto_sequencia_esperada.get_rect(
                center=(self.tela.get_width() // 2, 160),
            ),
        )
        self.tela.blit(
            self.texto_sequencia_tocada,
            self.texto_sequencia_tocada.get_rect(
                center=(self.tela.get_width() // 2, 190),
            ),
        )
        if self.motivo_fim:
            texto_motivo = self.fonte_sequencia.render(
                self.motivo_fim,
                True,
                (150, 0, 0),
            )
            self.tela.blit(
                texto_motivo,
                texto_motivo.get_rect(
                    center=(self.tela.get_width() // 2, 225),
                ),
            )

        self.tela.blit(self.imagem_gato, self.area_imagem_gato)

        instrucao = self.fonte_texto.render(
            "Digite seu nome se quiser salvar no ranking",
            True,
            (0, 0, 0),
        )
        self.tela.blit(
            instrucao,
            instrucao.get_rect(center=(self.tela.get_width() // 2, 495)),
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

    def _criar_texto_sequencia(self, titulo, sequencia):
        if sequencia is None:
            notas = "Não reconhecida"
        elif sequencia:
            notas = " - ".join(sequencia)
        else:
            notas = "—"

        texto = f"{titulo}: {notas}"
        tamanho_fonte = 24
        largura_maxima = self.tela.get_width() - 40
        fonte = self.fonte_sequencia
        while fonte.size(texto)[0] > largura_maxima and tamanho_fonte > 16:
            tamanho_fonte -= 2
            fonte = pygame.font.SysFont("impact", tamanho_fonte)
        return fonte.render(texto, True, (0, 0, 0))

    def _voltar_ao_menu(self):
        nome = self.nome.strip()
        if nome:
            salvar_pontuacao(nome, self.pontuacao, self.modo)

        pygame.key.stop_text_input()
        self.ao_voltar()
