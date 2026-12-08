from pathlib import Path

import pygame
from scipy.io.wavfile import read

from audio.analysis import analyze_audio
from audio.recorder import AudioRecorder, AudioRecorderError
from backend.notes import NOTE_NAMES, NotePlayer


ASSETS = Path(__file__).resolve().parent.parent / "assets"


class NoteTestScreen:
    TAMANHO_BOTAO = 180
    NOTAS = NOTE_NAMES
    NOTE_LABELS = {
        "C": "DÓ",
        "C#": "DÓ#",
        "D": "RÉ",
        "D#": "RÉ#",
        "E": "MI",
        "F": "FÁ",
        "F#": "FÁ#",
        "G": "SOL",
        "G#": "SOL#",
        "A": "LÁ",
        "A#": "LÁ#",
        "B": "SI",
    }

    def __init__(self, tela, ao_voltar):
        self.tela = tela
        self.ao_voltar = ao_voltar
        self.audio = NotePlayer()
        self.gravador = AudioRecorder()
        self.intervalo = 150
        self.etapa = "selecionando"
        self.nota_esperada = None
        self.mensagem = None
        self.fim_audio = 0

        self.fonte_titulo = pygame.font.SysFont("impact", 58)
        self.fonte_titulo.set_bold(True)
        self.fonte_nota = pygame.font.SysFont("impact", 48)
        self.fonte_nota.set_bold(True)
        self.fonte_instrucao = pygame.font.SysFont("impact", 28)
        self.fonte_status = pygame.font.SysFont("impact", 30)
        self.fonte_status.set_bold(True)
        self.fonte_botao = pygame.font.SysFont("impact", 18)
        self.fonte_botao.set_bold(True)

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

        caminho_botao = ASSETS / "images" / "buttom" / "button.png"
        imagem_botao = pygame.image.load(str(caminho_botao)).convert_alpha()
        self.img_botao_acao = pygame.transform.smoothscale(
            imagem_botao,
            (280, 62),
        )
        self.botao_acao = self.img_botao_acao.get_rect(
            center=(self.tela.get_width() // 2, 680),
        )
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
            if evento.type != pygame.MOUSEBUTTONDOWN or evento.button != 1:
                continue

            if self.botao_voltar.collidepoint(evento.pos):
                self.cancel_capture()
                self.ao_voltar()
                return

            if self.etapa in ("aguardando_toque", "gravando"):
                if self.botao_acao.collidepoint(evento.pos):
                    if self.etapa == "aguardando_toque":
                        self._iniciar_gravacao()
                    else:
                        self._finalizar_gravacao()
                    return

            if self.etapa in ("selecionando", "resultado"):
                for nota, botao in zip(self.NOTAS, self.botoes):
                    if botao.collidepoint(evento.pos):
                        self._tocar_nota(nota)
                        return

    def _tocar_nota(self, nota):
        self.nota_esperada = nota
        self.mensagem = None
        self.audio.tocar(nota)
        duracao = round(self.audio.sons[nota].get_length() * 1000)
        self.fim_audio = pygame.time.get_ticks() + duracao
        self.etapa = "ouvindo"

    def update(self):
        if self.etapa == "ouvindo" and pygame.time.get_ticks() >= self.fim_audio:
            self.etapa = "aguardando_toque"

    def _iniciar_gravacao(self):
        try:
            self.gravador.start()
        except AudioRecorderError as error:
            self.mensagem = "MICROFONE INDISPONÍVEL"
            print(f"Erro ao iniciar gravação: {error}")
            return

        self.etapa = "gravando"
        self.mensagem = None

    def _finalizar_gravacao(self):
        try:
            arquivo = self.gravador.stop()
            sample_rate, samples = read(arquivo)
            notas = analyze_audio(samples, sample_rate)
        except AudioRecorderError as error:
            self.mensagem = "FALHA NA GRAVAÇÃO"
            print(f"Erro ao finalizar gravação: {error}")
            self.etapa = "aguardando_toque"
            return
        except (OSError, ValueError) as error:
            self.mensagem = "NÃO FOI POSSÍVEL ANALISAR O ÁUDIO"
            print(f"Erro ao analisar gravação: {error}")
            self.etapa = "resultado"
            return

        notas_detectadas = [
            nota
            for nota in notas
            if nota.note_name is not None
        ]
        if not notas_detectadas:
            self.mensagem = "NÃO FOI POSSÍVEL IDENTIFICAR A NOTA"
            self.etapa = "resultado"
            return

        nomes = [
            self.NOTE_LABELS.get(nota.note_name, nota.note_name)
            for nota in notas_detectadas
        ]
        if len(notas_detectadas) == 1:
            nota_detectada = nomes[0]
            frequencia = notas_detectadas[0].frequency_hz
            if nota_detectada == self.nota_esperada:
                self.mensagem = (
                    f"CORRETO: {nota_detectada} ({frequencia:.1f} HZ)"
                )
            else:
                self.mensagem = (
                    f"ESPERADA {self.nota_esperada}; "
                    f"DETECTADA {nota_detectada}"
                )
        else:
            self.mensagem = f"NOTAS DETECTADAS: {', '.join(nomes)}"
        self.etapa = "resultado"

    def cancel_capture(self):
        self.gravador.cancel()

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

        instrucoes = {
            "selecionando": "ESCOLHA A NOTA QUE O GATO VAI TOCAR",
            "ouvindo": "OUÇA A NOTA",
            "aguardando_toque": "AGORA TOQUE A MESMA NOTA",
            "gravando": "TOQUE A NOTA E CLIQUE EM TERMINEI",
            "resultado": "CLIQUE EM OUTRA NOTA PARA TESTAR",
        }
        instrucao = self.fonte_instrucao.render(
            instrucoes[self.etapa],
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

        if self.etapa in ("aguardando_toque", "gravando"):
            texto_botao = (
                "TERMINEI" if self.etapa == "gravando" else "TOCAR A SUA NOTA"
            )
            self.tela.blit(self.img_botao_acao, self.botao_acao)
            imagem_texto = self.fonte_botao.render(
                texto_botao,
                True,
                (0, 0, 0),
            )
            self.tela.blit(
                imagem_texto,
                imagem_texto.get_rect(center=self.botao_acao.center),
            )

        if self.mensagem is not None:
            texto_resultado = self.fonte_status.render(
                self.mensagem,
                True,
                (0, 0, 0),
            )
            self.tela.blit(
                texto_resultado,
                texto_resultado.get_rect(
                    center=(
                        self.tela.get_width() // 2,
                        620 if self.etapa in ("aguardando_toque", "gravando")
                        else 670,
                    ),
                ),
            )

        indice_x = (agora // self.intervalo) % len(self.x_frames)
        imagem_x = self.x_frames[indice_x]
        self.botao_voltar = imagem_x.get_rect(
            topright=(self.tela.get_width() - 20, 20),
        )
        self.tela.blit(imagem_x, self.botao_voltar)
