"""Pré-processamento de sinais de áudio mono."""

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt


def preprocess_audio(
    samples,
    sample_rate,
    low_cutoff=20.0,
    high_cutoff=5000.0,
):
    """Remove DC, filtra frequências fora da faixa útil e normaliza o pico."""
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim != 1:
        raise ValueError("O sinal deve ser mono (um vetor unidimensional).")
    if sample_rate <= 0:
        raise ValueError("A taxa de amostragem deve ser positiva.")
    if low_cutoff <= 0 or high_cutoff <= low_cutoff:
        raise ValueError("A faixa do filtro é inválida.")
    if high_cutoff >= sample_rate / 2:
        raise ValueError("A frequência de corte máxima deve ser menor que Nyquist.")
    if not np.all(np.isfinite(samples)):
        raise ValueError("O sinal contém valores não finitos.")
    if samples.size == 0:
        return samples.copy()

    centered = samples - np.mean(samples)
    if np.max(np.abs(centered)) == 0:
        return np.zeros_like(centered)

    filter_sos = butter(
        4,
        [low_cutoff, high_cutoff],
        btype="bandpass",
        fs=sample_rate,
        output="sos",
    )
    pad_length = 3 * (2 * len(filter_sos) + 1)
    if centered.size > pad_length:
        filtered = sosfiltfilt(filter_sos, centered)
    else:
        filtered = sosfilt(filter_sos, centered)

    peak = np.max(np.abs(filtered))
    if peak == 0:
        return np.zeros_like(filtered)
    return filtered / peak
