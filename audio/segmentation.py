"""Segmentação de notas por energia de curto prazo."""

import numpy as np


def segment_notes(
    samples,
    sample_rate,
    frame_ms=20.0,
    hop_ms=10.0,
    min_note_duration_ms=70.0,
    min_silence_ms=100.0,
    relative_threshold=0.12,
    absolute_threshold=0.02,
):
    """Retorna intervalos (início, fim) em amostras para cada nota detectada.

    A energia RMS de quadros curtos define os trechos ativos. Lacunas de
    silêncio menores que ``min_silence_ms`` são unidas para tolerar variações
    naturais de volume durante uma nota.
    """
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim != 1:
        raise ValueError("O sinal deve ser mono (um vetor unidimensional).")
    if sample_rate <= 0:
        raise ValueError("A taxa de amostragem deve ser positiva.")
    if not np.all(np.isfinite(samples)):
        raise ValueError("O sinal contém valores não finitos.")
    if frame_ms <= 0 or hop_ms <= 0 or min_note_duration_ms < 0:
        raise ValueError("As durações de quadro, salto e nota devem ser válidas.")
    if min_silence_ms < 0:
        raise ValueError("A duração mínima de silêncio não pode ser negativa.")
    if not 0 < relative_threshold < 1 or absolute_threshold < 0:
        raise ValueError("Os limiares de energia devem ser válidos.")
    if samples.size == 0:
        return []

    frame_length = max(1, round(sample_rate * frame_ms / 1000))
    hop_length = max(1, round(sample_rate * hop_ms / 1000))
    starts = list(range(0, max(1, samples.size - frame_length + 1), hop_length))
    last_start = max(0, samples.size - frame_length)
    if starts[-1] != last_start:
        starts.append(last_start)

    rms_values = np.empty(len(starts), dtype=np.float64)
    for index, start in enumerate(starts):
        frame = samples[start : start + frame_length]
        rms_values[index] = np.sqrt(np.mean(frame**2))

    peak_rms = float(np.max(rms_values))
    if peak_rms <= 0:
        return []

    noise_floor = float(np.percentile(rms_values, 20))
    threshold = max(
        absolute_threshold,
        peak_rms * relative_threshold,
        min(noise_floor * 2.5, peak_rms * 0.5),
    )
    active = rms_values >= threshold
    active_indices = np.flatnonzero(active)
    if active_indices.size == 0:
        return []

    max_gap_frames = int(
        np.floor(min_silence_ms / 1000 * sample_rate / hop_length)
    )
    groups = []
    group_start = previous = int(active_indices[0])
    for frame_index in active_indices[1:]:
        frame_index = int(frame_index)
        if frame_index - previous - 1 > max_gap_frames:
            groups.append((group_start, previous))
            group_start = frame_index
        previous = frame_index
    groups.append((group_start, previous))

    min_note_samples = round(sample_rate * min_note_duration_ms / 1000)
    segments = []
    for first_frame, last_frame in groups:
        start = starts[first_frame]
        end = min(samples.size, starts[last_frame] + frame_length)
        if end - start >= min_note_samples:
            segments.append((start, end))
    return segments
