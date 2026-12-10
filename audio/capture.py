"""Ferramenta de linha de comando para gravar e analisar uma nota."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write

from audio.analysis import analyze_audio
from audio.spectrogram import plot_spectrogram


SAMPLE_RATE = 44_100
CHANNELS = 1
DURATION_SECONDS = 7.0
RECORDINGS_DIR = Path(__file__).resolve().parent / "gravacoes"
OUTPUT_FILE = RECORDINGS_DIR / "gravacao_teste.wav"


def choose_input_device():
    """Lista entradas de áudio e retorna o dispositivo escolhido."""
    devices = sd.query_devices()
    input_devices = [
        (index, device)
        for index, device in enumerate(devices)
        if device["max_input_channels"] > 0
    ]

    print("\nDispositivos de entrada disponíveis:")
    for index, device in input_devices:
        print(f"  {index}: {device['name']}")

    default_input = sd.default.device[0]
    selection = input(
        "\nEscolha o número de uma entrada ou aperte Enter para usar o padrão: "
    ).strip()

    if not selection:
        if default_input is None or default_input < 0:
            raise RuntimeError("Não há um dispositivo de entrada padrão.")
        return default_input

    if not selection.isdigit():
        raise ValueError("O número do dispositivo deve ser um inteiro.")

    device_index = int(selection)
    if device_index >= len(devices):
        raise ValueError(f"Dispositivo inexistente: {device_index}.")
    if devices[device_index]["max_input_channels"] <= 0:
        raise ValueError(f"O dispositivo {device_index} não possui entrada.")
    return device_index


def record_audio(input_device, duration=DURATION_SECONDS, sample_rate=SAMPLE_RATE):
    """Grava áudio mono e devolve um vetor de amostras float32."""
    if duration <= 0 or sample_rate <= 0:
        raise ValueError("A duração e a taxa de amostragem devem ser positivas.")

    print(f"\nGravando por {duration:.1f} segundo(s). Toque uma nota...")
    recording = sd.rec(
        frames=int(sample_rate * duration),
        samplerate=sample_rate,
        channels=CHANNELS,
        dtype="float32",
        device=input_device,
    )
    sd.wait()
    return recording[:, 0]


def save_recording(samples, sample_rate=SAMPLE_RATE):
    """Salva amostras float como WAV PCM de 16 bits."""
    clipped = np.clip(samples, -1.0, 1.0)
    pcm16 = (clipped * 32767).astype(np.int16)
    RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
    write(OUTPUT_FILE, sample_rate, pcm16)
    return OUTPUT_FILE


def plot_waveform(samples, sample_rate=SAMPLE_RATE):
    """Mostra a forma de onda gravada."""
    time_axis = np.arange(len(samples)) / sample_rate
    plt.figure(figsize=(11, 4))
    plt.plot(time_axis, samples, linewidth=0.7)
    plt.title("Forma de onda da gravação")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Amplitude")
    plt.xlim(0, len(samples) / sample_rate)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def main():
    try:
        input_device = choose_input_device()
        input("\nPressione Enter para começar a gravação...")
        samples = record_audio(input_device)

        print(f"\nTaxa de amostragem: {SAMPLE_RATE} Hz")
        print(f"Amostras: {len(samples)}")
        print(f"Duração: {len(samples) / SAMPLE_RATE:.3f} s")
        print(f"Amplitude: {np.min(samples):.4f} a {np.max(samples):.4f}")

        notes = analyze_audio(samples, SAMPLE_RATE)
        if not notes:
            print("Nenhuma nota foi detectada.")
        for index, note in enumerate(notes, start=1):
            if note.frequency_hz is None:
                print(f"Nota {index}: frequência fundamental não estimada.")
            else:
                print(
                    f"Nota {index}: {note.frequency_hz:.2f} Hz; "
                    f"nota {note.note_name}; "
                    f"altura relativa {note.relative_semitones:+d} semitons "
                    f"({note.start_seconds:.2f}–{note.end_seconds:.2f} s)"
                )

        recording_path = save_recording(samples)
        print(f"Gravação salva em: {recording_path}")
        spectrogram_path = plot_spectrogram(recording_path)
        print(f"Espectrograma salvo em: {spectrogram_path}")
        plot_waveform(samples)

        if input("\nDeseja reproduzir a gravação? (s/n): ").strip().lower() == "s":
            sd.play(samples, samplerate=SAMPLE_RATE)
            sd.wait()
    except sd.PortAudioError as error:
        print(f"\nErro ao acessar o dispositivo de áudio: {error}")
    except (RuntimeError, ValueError) as error:
        print(f"\nNão foi possível gravar: {error}")


if __name__ == "__main__":
    main()
