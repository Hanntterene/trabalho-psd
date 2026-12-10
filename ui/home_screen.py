from pathlib import Path

import pygame


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class HomeScreen:
    def __init__(self, tela, ao_escolher=None):
        self.tela = tela
        self.ao_escolher = ao_escolher
        self._inicializar_tela()

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.MOUSEMOTION:
                self.botao_selecionado = None
                for indice, botao in enumerate(self.botoes):
                    if botao.collidepoint(evento.pos):
                        self.botao_selecionado = indice

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.botao_tutorial.collidepoint(evento.pos):
                    if self.ao_escolher is not None:
                        self.ao_escolher("TUTORIAL")
                    return

                indice = next(
                    (
                        indice
                        for indice, botao in enumerate(self.botoes)
                        if botao.collidepoint(evento.pos)
                    ),
                    None,
                )
                if indice is not None:
                    self.botao_selecionado = indice
                    opcao = self.opcoes[indice]
                    if self.ao_escolher is not None:
                        self.ao_escolher(opcao)

    def update(self):
        pass

    def draw(self):
        # Primeiro limpa a tela.
        self.tela.fill((255, 255, 255))

        # Depois desenha a borda e o título.
        def draw(self):
            self.tela.fill((255, 255, 255))

        indice = (
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.bordas)

        self.tela.blit(self.bordas[indice], (0, 0))

        indice_meowbeat = (
            pygame.time.get_ticks() // 150
        ) % len(self.posicoes_meowbeatx)

        y = self.posicoes_meowbeaty[indice_meowbeat]

        x = (self.tela.get_width() // 2 - self.img_meowbeat.get_width() // 2 + self.posicoes_meowbeatx[indice_meowbeat])


        self.tela.blit(self.img_meowbeat, (x, y))

        # Desenha a mesma imagem três vezes, uma caixa abaixo da outra.
        for indice, texto in enumerate(self.opcoes):
            botao = self.botoes[indice]
            self.tela.blit(self.img_botao, botao)
            texto_renderizado = self.fonte_botoes.render(texto, True, (0, 0, 0))
            posicao_texto = texto_renderizado.get_rect(
                center=botao.center,
            )
            self.tela.blit(texto_renderizado, posicao_texto)

        if self.botao_selecionado is not None:
            botao = self.botoes[self.botao_selecionado]
            indice_x = (
                pygame.time.get_ticks() // self.intervalo
            ) % len(self.x_frames)
            rect_x = self.x_frames[indice_x].get_rect(
                midright=(botao.left + 70, botao.centery),
            )
            self.tela.blit(self.x_frames[indice_x], rect_x)

        indice_borda = (pygame.time.get_ticks() // self.intervalo) % len(self.bordas)
        self.tela.blit(self.bordas[indice_borda], (0, 0))

        indice_pata1 = (        
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.pata)
        self.tela.blit(self.pata[indice_pata1], (225,190))

        indice_pata3 = (        
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.pata_defasada)

        imagem_pata_girada1 = pygame.transform.rotate(
            self.pata_defasada[indice_pata3],
            45,
        )

        self.tela.blit(
            imagem_pata_girada1,
            (225 + self.img_meowbeat.get_width(), 140),
        )

        indice_pata2 = (
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.pata_defasada)

        imagem_pata_girada2 = pygame.transform.rotate(
            self.pata_defasada[indice_pata2],
            45,
        )

        self.tela.blit(imagem_pata_girada2, (170, 150))

        indice_pata4 = (        
            pygame.time.get_ticks() // self.intervalo
                ) % len(self.pata)
        self.tela.blit(self.pata[indice_pata4], (260+self.img_meowbeat.get_width(),110))

        indice_gato= (
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.gatos)
        self.tela.blit(self.gatos[indice_gato], (0, 0))

        indice_star1 = (
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.stars)
        self.tela.blit(self.stars[indice_star1], (200,100))

        indice_star2 = (
            pygame.time.get_ticks() // self.intervalo
        ) % len(self.stars)
        self.tela.blit(self.stars[indice_star2], (210 + self.img_meowbeat.get_width(),195))

        img_star_girada = pygame.transform.rotate(
            self.star_defasada[indice_star2],
            45,
        )
        self.tela.blit(img_star_girada, (self.img_meowbeat.get_width()//2 + 235,125))
        self.tela.blit(self.img_tutorial, self.botao_tutorial)
        texto_tutorial = self.fonte_tutorial.render("TUTORIAL", True, (0, 0, 0))
        self.tela.blit(
            texto_tutorial,
            texto_tutorial.get_rect(center=self.botao_tutorial.center),
        )

    def _inicializar_tela(self):
        self.posicoes_meowbeatx = [-3, 0, 2]
        self.posicoes_meowbeaty = [100, 103, 100]
        self.fonte_titulo = pygame.font.SysFont("impact", 96)
        self.fonte_botoes = pygame.font.SysFont("impact", 38)

        self.fonte_titulo.set_bold(True)

        self.img_meowbeat = self.fonte_titulo.render("MEOW  BEAT", True, (0, 0, 0))

        self.intervalo = 150

        self.opcoes = ["JOGAR", "TESTAR NOTAS", "RANKING"]
        self.botao_selecionado = None

        caminho_botao = ASSETS / "images" / "buttom" / "button.png"
        imagem_botao = pygame.image.load(
            str(caminho_botao),
        ).convert_alpha()
        self.img_botao = pygame.transform.smoothscale(
            imagem_botao,
            (390, 110),
        )
        self.img_tutorial = pygame.transform.smoothscale(
            imagem_botao,
            (160, 54),
        )
        self.fonte_tutorial = pygame.font.SysFont("impact", 23)
        self.botao_tutorial = self.img_tutorial.get_rect(
            bottomright=(
                self.tela.get_width() - 24,
                self.tela.get_height() - 24,
            ),
        )

        espacamento = 10
        x_botao = self.tela.get_width() // 2 - self.img_botao.get_width() // 2
        y_inicial = 250
        self.botoes = [
            self.img_botao.get_rect(
                topleft=(
                    x_botao,
                    y_inicial + indice * (self.img_botao.get_height() + espacamento),
                ),
            )
            for indice in range(len(self.opcoes))
        ]

        self.x_frames = []
        for i in range(1, 3):
            caminho_x = ASSETS / "images" / "buttom" / "X" / f"X{i}.png"
            imagem_x = pygame.image.load(str(caminho_x)).convert_alpha()
            imagem_x = pygame.transform.smoothscale(imagem_x, (35, 35))
            self.x_frames.append(imagem_x)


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

        self.gatos = []
        for i in range(1, 4):
            nome = f"cat{i}.png"
            caminho = ASSETS / "images" / "cat" / nome
            img_cat = pygame.image.load(str(caminho)).convert_alpha()
            img = pygame.transform.scale(
                img_cat,
                self.tela.get_size(),
            )
            self.gatos.append(img)

        self.pata = []
        for i in range(1, 5):
            nome = f"pata{i}.png"
            caminho = ASSETS / "images" / "pata" / nome
            img_pata = pygame.image.load(str(caminho)).convert_alpha()
            img = pygame.transform.scale(
                img_pata,
                (50, 50),
            )
            self.pata.append(img)

        self.pata_defasada = self.pata[1:] + self.pata[:1]

        self.stars = []
        for i in range(1, 4):
            nome = f"star{i}.png"
            caminho = ASSETS / "images" / "star" / nome
            img_star = pygame.image.load(str(caminho)).convert_alpha()
            img = pygame.transform.scale(
                img_star,
                (50, 50),
            )
            self.stars.append(img)

            self.star_defasada = self.stars[1:] + self.stars[:1]

            self.buttons = []