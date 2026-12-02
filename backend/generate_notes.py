import random
import struct
import wave
from pathlib import Path


SAMPLE_RATE = 44100
DURATION = 0.75
DECAY = 0.996
FREQUENCIES = {
    "do": 261.63,
    "re": 293.66,
    "mi": 329.63,
    "fa": 349.23,
    "sol": 392.00,
    "la": 440.00,
    "si": 493.88,
}
SOUNDS_DIR = Path(__file__).resolve().parent / "sounds"


def _gerar_amostras(frequencia):
    quantidade = int(SAMPLE_RATE * DURATION)
    tamanho_atraso = round(SAMPLE_RATE / frequencia)
    gerador = random.Random(round(frequencia * 100))
    linha_atraso = [
        gerador.uniform(-1, 1)
        for _ in range(tamanho_atraso)
    ]
    valores = []
    indice_linha = 0

    for indice in range(quantidade):
        amostra = linha_atraso[indice_linha]
        indice_seguinte = (indice_linha + 1) % tamanho_atraso
        # A média amostral reduz os harmônicos a cada volta, como uma corda real.
        linha_atraso[indice_linha] = (
            (amostra + linha_atraso[indice_seguinte]) * 0.5 * DECAY
        )
        indice_linha = indice_seguinte

        ataque = min(1, indice / (SAMPLE_RATE * 0.004))
        valores.append(amostra * ataque)

    pico = max(abs(valor) for valor in valores)
    amostras = bytearray()
    for valor in valores:
        valor_normalizado = int(valor / pico * 0.8 * 32767)
        amostras.extend(struct.pack("<h", valor_normalizado))

    return amostras


def gerar_notas():
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)

    for nome, frequencia in FREQUENCIES.items():
        caminho = SOUNDS_DIR / f"{nome}.wav"
        with wave.open(str(caminho), "wb") as arquivo:
            arquivo.setnchannels(1)
            arquivo.setsampwidth(2)
            arquivo.setframerate(SAMPLE_RATE)
            arquivo.writeframes(_gerar_amostras(frequencia))


if __name__ == "__main__":
    gerar_notas()
