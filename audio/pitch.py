
from enum import IntEnum

import numpy as np
import math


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
    min_frequency=20.0,
    max_frequency=5000.0,
    min_periods=2.0,
    min_correlation=0.30,
    relative_peak_threshold=0.85,
    debug=True,
):
    """
    Estima a frequência fundamental utilizando autocorrelação.

    Recursos:
    - Ajuste adaptativo da frequência mínima.
    - Seleção de picos pela correlação.
    - Interpolação parabólica validada.
    - Diagnóstico das etapas do processamento.

    Retorna None quando não encontra uma estimativa confiável.
    """

    def log(message):
        if debug:
            print(message)

    # --------------------------------------------------
    # 1. VALIDAÇÃO DAS ENTRADAS
    # --------------------------------------------------

    samples = np.asarray(samples, dtype=np.float64)

    if samples.ndim != 1:
        raise ValueError("O sinal deve ser mono.")

    if sample_rate <= 0:
        raise ValueError("A taxa de amostragem deve ser positiva.")

    if min_frequency <= 0 or max_frequency <= min_frequency:
        raise ValueError("O intervalo de frequências é inválido.")

    if max_frequency >= sample_rate / 2:
        raise ValueError("A frequência máxima deve ser menor que Nyquist.")

    if min_periods < 1.5:
        raise ValueError("O número mínimo de períodos deve ser >= 1.5.")

    if samples.size < 8 or not np.all(np.isfinite(samples)):
        log("REJEITADO: sinal muito curto ou contém valores inválidos.")
        return None

    sample_count = samples.size

    log(f"\nQuantidade de amostras: {sample_count}")

    # Remove o componente DC.
    samples = samples - np.mean(samples)

    rms = np.sqrt(np.mean(samples**2))

    if rms < 1e-6:
        log("REJEITADO: sinal praticamente silencioso.")
        return None

    log(f"Amplitude RMS: {rms:.6f}")

    # --------------------------------------------------
    # 2. AJUSTE ADAPTATIVO DA FREQUÊNCIA MÍNIMA
    # --------------------------------------------------

    min_supported_frequency = (
        min_periods * sample_rate / sample_count
    )

    effective_min_frequency = max(
        min_frequency,
        min_supported_frequency
    )

    log(
        f"Frequência mínima efetiva: "
        f"{effective_min_frequency:.2f} Hz"
    )

    if effective_min_frequency >= max_frequency:
        log("REJEITADO: segmento insuficiente para a faixa solicitada.")
        return None

    # --------------------------------------------------
    # 3. CÁLCULO DA AUTOCORRELAÇÃO UTILIZANDO FFT
    # --------------------------------------------------

    fft_size = 1 << (2 * sample_count - 1).bit_length()

    spectrum = np.fft.rfft(samples, n=fft_size)

    autocorrelation = np.fft.irfft(
        spectrum * np.conjugate(spectrum)
    )[:sample_count]

    # --------------------------------------------------
    # 4. NORMALIZAÇÃO DA AUTOCORRELAÇÃO
    # --------------------------------------------------

    min_lag = max(
        1,
        math.ceil(sample_rate / max_frequency)
    )

    max_lag = min(
        sample_count - 2,
        math.floor(sample_rate / effective_min_frequency)
    )

    if min_lag >= max_lag:
        log("REJEITADO: intervalo de atrasos inválido.")
        return None

    cumulative_energy = np.concatenate(
        ([0.0], np.cumsum(samples**2))
    )

    lags = np.arange(min_lag, max_lag + 1)

    left_energy = cumulative_energy[sample_count - lags]

    right_energy = (
        cumulative_energy[sample_count]
        - cumulative_energy[lags]
    )

    denominator = np.sqrt(left_energy * right_energy)

    correlations = np.divide(
        autocorrelation[lags],
        denominator,
        out=np.zeros_like(denominator),
        where=denominator > 0,
    )

    if correlations.size < 3:
        log("REJEITADO: quantidade insuficiente de atrasos.")
        return None

    # --------------------------------------------------
    # 5. IDENTIFICAÇÃO DOS PICOS
    # --------------------------------------------------

    peak_indices = np.flatnonzero(
        (correlations[1:-1] >= correlations[:-2])
        & (correlations[1:-1] > correlations[2:])
    ) + 1

    if peak_indices.size == 0:
        log("REJEITADO: nenhum pico local encontrado.")
        return None

    peak_values = correlations[peak_indices]

    strongest_peak = np.max(peak_values)

    log(f"Maior correlação: {strongest_peak:.4f}")
    log(f"Quantidade de picos: {peak_indices.size}")

    if strongest_peak < min_correlation:
        log("REJEITADO: correlação abaixo do limite mínimo.")
        return None

    # --------------------------------------------------
    # 6. SELEÇÃO DOS PICOS CONFIÁVEIS
    # --------------------------------------------------

    correlation_threshold = max(
        min_correlation,
        relative_peak_threshold * strongest_peak
    )

    reliable_mask = peak_values >= correlation_threshold

    reliable_peaks = peak_indices[reliable_mask]

    # Diagnóstico adicional: ordenar picos pela correlação

    sorted_positions = np.argsort(peak_values)[::-1]

    print("\n========== TOP 15 PICOS ==========")

    for position in sorted_positions[:15]:

        index = peak_indices[position]

        print(
            f"Lag: {lags[index]:5d} | "
            f"Frequência: {sample_rate / lags[index]:9.3f} Hz | "
            f"Correlação: {peak_values[position]:.5f} | "
            f"Confiável: "
            f"{peak_values[position] >= correlation_threshold}"
        )

    print("\n========== PICOS SELECIONADOS ==========")

    for index in reliable_peaks:

        print(
            f"Lag: {lags[index]:5d} | "
            f"Frequência: {sample_rate / lags[index]:9.3f} Hz | "
            f"Correlação: {correlations[index]:.5f}"
        )

    if reliable_peaks.size == 0:
        log("REJEITADO: nenhum pico atingiu o limite de correlação.")
        return None

    if debug:
        print("\nPicos encontrados:")

        for index, value in zip(peak_indices, peak_values):
            print(
                f"Atraso: {lags[index]:.2f} | "
                f"Frequência: {sample_rate / lags[index]:.2f} Hz | "
                f"Correlação: {value:.4f} | "
                f"{'ACEITO' if value >= correlation_threshold else 'REJEITADO'}"
            )

        print(
            f"\nLimite de correlação: "
            f"{correlation_threshold:.4f}"
        )

    # Escolhe o primeiro pico confiável.
    peak_index = reliable_peaks[0]

    # --------------------------------------------------
    # 7. INTERPOLAÇÃO PARABÓLICA
    # --------------------------------------------------

    left, center, right = correlations[
        peak_index - 1 : peak_index + 2
    ]

    curvature = left - 2 * center + right

    lag = float(lags[peak_index])

    if curvature < -1e-12:

        delta = 0.5 * (left - right) / curvature

        if np.isfinite(delta) and abs(delta) <= 0.5:
            lag += delta

            log(f"Interpolação aplicada: deslocamento {delta:.4f}")
        else:
            log("Interpolação descartada: deslocamento inválido.")

    else:
        log("Interpolação descartada: curvatura inválida.")

    # --------------------------------------------------
    # 8. ESTIMATIVA DA FREQUÊNCIA
    # --------------------------------------------------

    if lag <= 0:
        log("REJEITADO: atraso inválido.")
        return None

    frequency = sample_rate / lag

    if min_frequency <= frequency <= max_frequency:
        log(f"\nFrequência estimada: {frequency:.2f} Hz")
        return float(frequency)

    log(
        f"REJEITADO: frequência {frequency:.2f} Hz "
        f"fora do intervalo permitido."
    )

    return None
