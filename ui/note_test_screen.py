from pathlib import Path

import pygame

from backend.audio import NOTE_FILES, NotePlayer


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class NoteTestScreen:
    TAMANHO_BOTAO = 180
    DURACAO_TOQUE_AGORA_MS = 3000
    NOTAS = tuple(NOTE_FILES)

    def __init__(self, tela, ao_voltar):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.audio = NotePlayer()
        self.intervalo = 150

        self.fonte_titulo = pygame.font.SysFont("impact", 58)
        self.fonte_titulo.set_bold(True)
        self.fonte_nota = pygame.font.SysFont("impact", 48)
        self.fonte_nota.set_bold(True)
        self.fonte_instrucao = pygame.font.SysFont("impact", 28)
        self.fonte_status = pygame.font.SysFont("impact", 34)
        self.fonte_status.set_bold(True)
        self.etapa_prompt = None
        self.fim_etapa_prompt = 0
        self.fim_toque_agora = 0

        self.bordas = []
        for caminho in sorted((ASSETS / "images" / "border").glob("border*.png")):
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.bordas.append(
                pygame.transform.scale(imagem, self.tela.get_size()),
            )

        self.bordas_notas = []
        for caminho in sorted(
            (ASSETS / "images" / "border_notas").glob("bordern*.png")
        ):
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.bordas_notas.append(
                pygame.transform.smoothscale(
                    imagem,
                    (self.TAMANHO_BOTAO, self.TAMANHO_BOTAO),
                ),
            )

        self.x_frames = []
        for numero in range(1, 3):
            caminho = ASSETS / "images" / "buttom" / "X" / f"X{numero}.png"
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            self.x_frames.append(pygame.transform.smoothscale(imagem, (45, 45)))

        self.botoes = self._criar_botoes()
        self.botao_voltar = self.x_frames[0].get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )

    def _criar_botoes(self):
        largura = self.tela.get_width()
        topo_x = (largura - (4 * self.TAMANHO_BOTAO + 3 * 30)) // 2
        base_x = (largura - (3 * self.TAMANHO_BOTAO + 2 * 45)) // 2
        centros = [
            (topo_x + self.TAMANHO_BOTAO // 2 + indice * 210, 290)
            for indice in range(4)
        ]
        centros.extend(
            (base_x + self.TAMANHO_BOTAO // 2 + indice * 225, 505)
            for indice in range(3)
        )
        return [
            self.bordas_notas[0].get_rect(center=centro)
            for centro in centros
        ]

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.botao_voltar.collidepoint(evento.pos):
                    self.ao_voltar()
                    return

                for nota, botao in zip(self.NOTAS, self.botoes):
                    if botao.collidepoint(evento.pos):
                        self.audio.tocar(nota)
                        agora = pygame.time.get_ticks()
                        duracao_som = round(
                            self.audio.sons[nota].get_length() * 1000,
                        )
                        self.etapa_prompt = "ouca"
                        self.fim_etapa_prompt = agora + duracao_som
                        self.fim_toque_agora = (
                            self.fim_etapa_prompt + self.DURACAO_TOQUE_AGORA_MS
                        )
                        break

    def update(self):
        agora = pygame.time.get_ticks()
        if self.etapa_prompt == "ouca" and agora >= self.fim_etapa_prompt:
            if agora >= self.fim_toque_agora:
                self.etapa_prompt = None
            else:
                self.etapa_prompt = "toque_agora"
                self.fim_etapa_prompt = self.fim_toque_agora
        elif (
            self.etapa_prompt == "toque_agora"
            and agora >= self.fim_etapa_prompt
        ):
            self.etapa_prompt = None

    def draw(self):
        self.tela.fill((255, 255, 255))

        agora = pygame.time.get_ticks()
        indice_borda = (agora // self.intervalo) % len(self.bordas)
        self.tela.blit(self.bordas[indice_borda], (0, 0))

        deslocamento = (-2, 0, 2)[(agora // self.intervalo) % 3]
        titulo = self.fonte_titulo.render("TESTAR NOTAS", True, (0, 0, 0))
        self.tela.blit(
            titulo,
            titulo.get_rect(
                center=(self.tela.get_width() // 2 + deslocamento, 88),
            ),
        )

        instrucao = self.fonte_instrucao.render(
            "CLIQUE EM UMA NOTA PARA TESTÁ-LA",
            True,
            (0, 0, 0),
        )
        self.tela.blit(
            instrucao,
            instrucao.get_rect(center=(self.tela.get_width() // 2, 160)),
        )

        indice_moldura = (agora // self.intervalo) % len(self.bordas_notas)
        moldura = self.bordas_notas[indice_moldura]
        for nota, botao in zip(self.NOTAS, self.botoes):
            self.tela.blit(moldura, botao)
            texto = self.fonte_nota.render(nota, True, (0, 0, 0))
            self.tela.blit(texto, texto.get_rect(center=botao.center))

        if self.etapa_prompt == "ouca":
            texto_ouca = self.fonte_status.render("OUÇA", True, (0, 0, 0))
            self.tela.blit(
                texto_ouca,
                texto_ouca.get_rect(center=(self.tela.get_width() // 2, 620)),
            )
        elif self.etapa_prompt == "toque_agora":
            texto_tocar = self.fonte_status.render("TOQUE AGORA", True, (0, 0, 0))
            self.tela.blit(
                texto_tocar,
                texto_tocar.get_rect(center=(self.tela.get_width() // 2, 665)),
            )

        indice_x = (agora // self.intervalo) % len(self.x_frames)
        imagem_x = self.x_frames[indice_x]
        self.botao_voltar = imagem_x.get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        self.tela.blit(imagem_x, self.botao_voltar)
