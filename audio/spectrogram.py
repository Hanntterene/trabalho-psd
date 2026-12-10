"""Gera espectrogramas de gravações do MeowBeat.

Uso:
    python -m audio.spectrogram audio/gravacoes/gravacao_jogo.wav
    python -m audio.spectrogram audio/gravacoes/gravacao_jogo.wav --saida figura.png
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile
from scipy.signal import spectrogram

from audio.music import frequency_to_note_name
from audio.pitch import estimate_fundamental_frequency
from audio.preprocessing import preprocess_audio
from audio.segmentation import segment_notes


PT_NAMES = {
    "C": "DÓ", "C#": "DÓ#", "D": "RÉ", "D#": "RÉ#", "E": "MI", "F": "FÁ",
    "F#": "FÁ#", "G": "SOL", "G#": "SOL#", "A": "LÁ", "A#": "LÁ#", "B": "SI",
}


def note_label(frequency):
    return PT_NAMES[frequency_to_note_name(frequency)]


def load_wav_mono(path):
    """Lê o WAV, converte para float em [-1, 1] e para mono se precisar."""
    sample_rate, samples = wavfile.read(path)
    if np.issubdtype(samples.dtype, np.integer):
        limits = np.iinfo(samples.dtype)
        scale = max(abs(limits.min), abs(limits.max))
        samples = samples.astype(np.float64) / scale
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim == 2:
        samples = samples.mean(axis=1)
    return sample_rate, samples


def plot_spectrogram(path, output_path=None, max_frequency=2000.0):
    """Salva o espectrograma e retorna o caminho do arquivo gerado."""
    sample_rate, samples = load_wav_mono(path)
    if output_path is None:
        output_path = (
            Path(__file__).resolve().parent
            / "espectrogramas"
            / f"{Path(path).stem}_espectrograma.png"
        )
    else:
        output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Mesmo pipeline do jogo: filtra/normaliza, segmenta e estima f0
    processed = preprocess_audio(samples, sample_rate)
    segments = segment_notes(processed, sample_rate)
    notes = []
    for start, end in segments:
        frequency = estimate_fundamental_frequency(
            processed[start:end],
            sample_rate,
            debug=False,
        )
        notes.append((start / sample_rate, end / sample_rate, frequency))

    # STFT: janela de Hann de ~46 ms (2048 amostras), 75% de sobreposição
    window_length = 2048
    frequencies, times, power = spectrogram(
        processed,
        fs=sample_rate,
        window="hann",
        nperseg=window_length,
        noverlap=window_length * 3 // 4,
        nfft=4 * window_length,
        scaling="spectrum",
        mode="psd",
    )
    power_db = 10 * np.log10(power + 1e-12)
    power_db -= power_db.max()

    figure, (wave_axis, spec_axis) = plt.subplots(
        2,
        1,
        figsize=(9, 6),
        sharex=True,
        gridspec_kw={"height_ratios": [1, 3]},
    )

    # Forma de onda com as notas detectadas pela segmentação
    time_axis = np.arange(processed.size) / sample_rate
    wave_axis.plot(time_axis, processed, linewidth=0.5, color="0.3")
    for start_s, end_s, _ in notes:
        wave_axis.axvspan(start_s, end_s, color="tab:orange", alpha=0.2)
    wave_axis.set_ylabel("Amplitude")
    wave_axis.set_ylim(-1.05, 1.05)

    # Espectrograma em dB com a f0 estimada de cada nota por cima
    mesh = spec_axis.pcolormesh(
        times,
        frequencies,
        power_db,
        shading="gouraud",
        cmap="magma",
        vmin=-80,
        vmax=0,
    )
    for start_s, end_s, frequency in notes:
        if frequency is None:
            continue
        spec_axis.hlines(
            frequency,
            start_s,
            end_s,
            colors="cyan",
            linestyles="--",
            linewidth=1.2,
        )
        spec_axis.text(
            (start_s + end_s) / 2,
            min(frequency * 1.08, max_frequency * 0.95),
            f"{note_label(frequency)}\n{frequency:.1f} Hz",
            color="white",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    spec_axis.set_ylim(0, max_frequency)
    spec_axis.set_xlabel("Tempo (s)")
    spec_axis.set_ylabel("Frequência (Hz)")
    colorbar = figure.colorbar(mesh, ax=[wave_axis, spec_axis], pad=0.02)
    colorbar.set_label("Potência (dB)")

    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"Figura salva em {output_path}")
    for start_s, end_s, frequency in notes:
        name = note_label(frequency) if frequency else "-"
        f0_text = f"{frequency:.1f} Hz" if frequency else "não estimada"
        print(f"  {start_s:.2f}-{end_s:.2f} s  {f0_text}  {name}")
    return output_path


def generate_demo_wav(path, snr_db=10.0):
    """Cria uma sequência DÓ-RÉ-MI-SOL sintética, como os tons da Tabela 2.

    Cada nota tem 400 ms, fundamental + 2 harmônicos (1; 0,6; 0,4) e pausa
    de 250 ms. Ruído branco é somado com a SNR pedida.
    """
    sample_rate = 44_100
    frequencies = [261.63, 293.66, 329.63, 392.00]
    note_time = np.arange(int(0.4 * sample_rate)) / sample_rate
    envelope = np.minimum(1, np.minimum(note_time, note_time[::-1]) / 0.02)
    pause = np.zeros(int(0.25 * sample_rate))

    pieces = [pause]
    for frequency in frequencies:
        tone = sum(
            amplitude * np.sin(2 * np.pi * harmonic * frequency * note_time)
            for harmonic, amplitude in [(1, 1.0), (2, 0.6), (3, 0.4)]
        )
        pieces += [tone * envelope, pause]
    signal = np.concatenate(pieces)

    rng = np.random.default_rng(0)
    signal_power = np.mean(np.concatenate(pieces[1::2]) ** 2)
    noise_power = signal_power / 10 ** (snr_db / 10)
    signal = signal + rng.normal(0, np.sqrt(noise_power), signal.size)
    signal = 0.8 * signal / np.max(np.abs(signal))
    wavfile.write(path, sample_rate, (signal * 32767).astype(np.int16))
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("wav", nargs="?")
    parser.add_argument("--saida")
    parser.add_argument("--fmax", type=float, default=2000.0)
    parser.add_argument(
        "--demo",
        action="store_true",
        help="gera e analisa uma sequência sintética DÓ-RÉ-MI-SOL",
    )
    args = parser.parse_args()
    wav_path = args.wav
    if args.demo:
        wav_path = generate_demo_wav(wav_path or "sequencia_sintetica.wav")
    if wav_path is None:
        parser.error("informe um arquivo WAV ou use --demo")
    plot_spectrogram(wav_path, args.saida, args.fmax)
