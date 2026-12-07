"""Estimativa da frequência fundamental de sinais de áudio mono."""

from enum import IntEnum

import numpy as np


class Note(IntEnum):
    DO = 0
    RE = 1
    MI = 2
    FA = 3
    SOL = 4
    LA = 5
    SI = 6

    @property
    def label(self):
        return {
            Note.DO: "DÓ",
            Note.RE: "RÉ",
            Note.MI: "MI",
            Note.FA: "FÁ",
            Note.SOL: "SOL",
            Note.LA: "LÁ",
            Note.SI: "SI",
        }[self]


def estimate_fundamental_frequency(
    samples,
    sample_rate,
    min_frequency=50.0,
    max_frequency=1500.0,
):
    """Estima a frequência fundamental em Hz usando autocorrelação.

    Retorna ``None`` para sinais silenciosos, curtos ou sem um pico periódico
    confiável dentro do intervalo solicitado.
    """
    samples = np.asarray(samples, dtype=np.float64)

    if samples.ndim != 1:
        raise ValueError("O sinal deve ser mono (um vetor unidimensional).")
    if sample_rate <= 0:
        raise ValueError("A taxa de amostragem deve ser positiva.")
    if min_frequency <= 0 or max_frequency <= min_frequency:
        raise ValueError("O intervalo de frequências é inválido.")
    if max_frequency >= sample_rate / 2:
        raise ValueError("A frequência máxima deve ser menor que Nyquist.")
    if samples.size < 3 or not np.all(np.isfinite(samples)):
        return None

    samples = samples - np.mean(samples)
    if np.sqrt(np.mean(samples**2)) < 1e-6:
        return None

    sample_count = samples.size
    fft_size = 1 << (2 * sample_count - 1).bit_length()
    spectrum = np.fft.rfft(samples, n=fft_size)
    autocorrelation = np.fft.irfft(spectrum * np.conjugate(spectrum))[:sample_count]

    min_lag = max(1, int(sample_rate / max_frequency))
    max_lag = min(sample_count - 2, int(sample_rate / min_frequency))
    if min_lag >= max_lag:
        return None

    cumulative_energy = np.concatenate(([0.0], np.cumsum(samples**2)))
    lags = np.arange(min_lag, max_lag + 1)
    left_energy = cumulative_energy[sample_count - lags]
    right_energy = cumulative_energy[sample_count] - cumulative_energy[lags]
    denominator = np.sqrt(left_energy * right_energy)
    correlations = np.divide(
        autocorrelation[lags],
        denominator,
        out=np.zeros_like(denominator),
        where=denominator > 0,
    )

    if correlations.size < 3:
        return None

    peak_indices = np.flatnonzero(
        (correlations[1:-1] >= correlations[:-2])
        & (correlations[1:-1] > correlations[2:])
    ) + 1
    if peak_indices.size == 0:
        return None

    peak_values = correlations[peak_indices]
    strongest_peak = np.max(peak_values)
    if strongest_peak < 0.1:
        return None

    # Prefer the earliest strong peak to avoid mistaking a harmonic for the
    # fundamental when its autocorrelation peak is slightly stronger.
    reliable_peaks = peak_indices[peak_values >= 0.9 * strongest_peak]
    peak_index = reliable_peaks[0]
    lag = float(lags[peak_index])

    left, center, right = correlations[peak_index - 1 : peak_index + 2]
    curvature = left - 2 * center + right
    if curvature != 0:
        lag += 0.5 * (left - right) / curvature

    frequency = sample_rate / lag
    if min_frequency <= frequency <= max_frequency:
        return float(frequency)
    return None
