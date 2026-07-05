"""
Persona B: demodulación — señal de audio -> bits.

Ver docs/PROTOCOL.md secciones 4 y 5.
"""
import math

import numpy as np

from src.common.params import (
    SAMPLE_RATE, F_SPACE, F_MARK, AMPLITUDE, SAMPLES_PER_SYMBOL, BARKER_13,
)

# Umbral relativo al máximo teórico de correlación (autocorrelación perfecta
# del Barker-13). Ajustable si en pruebas reales con parlante/mic la
# atenuación hace que nunca se supere (bajar) o si aparecen falsos
# positivos por lóbulos laterales (subir).
PREAMBLE_THRESHOLD_RATIO = 0.65


def goertzel_magnitude(samples: np.ndarray, target_freq: float) -> float:
    """Algoritmo de Goertzel: magnitud de la componente target_freq en samples.

    samples debe tener largo SAMPLES_PER_SYMBOL.
    Referencia: cualquier implementación estándar de Goertzel de una sola
    frecuencia (no hace falta usar FFT completa).
    """
    n = len(samples)
    k = int(round(n * target_freq / SAMPLE_RATE))
    omega = 2 * math.pi * k / n
    coeff = 2 * math.cos(omega)

    s_prev, s_prev2 = 0.0, 0.0
    for x in samples:
        s = x + coeff * s_prev - s_prev2
        s_prev2, s_prev = s_prev, s

    power = s_prev2 ** 2 + s_prev ** 2 - coeff * s_prev * s_prev2
    return math.sqrt(max(power, 0.0))


def generate_barker_signal() -> np.ndarray:
    """Genera la forma de onda esperada del preámbulo Barker-13
    (mismo BFSK que usa el TX) para usarla como referencia de correlación.

    Reutilizar la misma lógica de tono que src/tx/modulator.bit_to_tone,
    pero OJO: BARKER_13 usa +1/-1, hay que mapear +1->F_MARK, -1->F_SPACE.
    """
    t = np.arange(SAMPLES_PER_SYMBOL) / SAMPLE_RATE

    def _tone(freq: float) -> np.ndarray:
        return AMPLITUDE * np.sin(2 * np.pi * freq * t)

    tones = [_tone(F_MARK) if sym == 1 else _tone(F_SPACE) for sym in BARKER_13]
    return np.concatenate(tones)


def detect_preamble(signal: np.ndarray) -> int:
    """Encuentra el índice de muestra donde TERMINA el preámbulo
    (es decir, donde empieza el primer símbolo de datos).

    Usar np.correlate(signal, barker_signal, mode='valid') y buscar el
    pico. Devolver -1 si no se encuentra un pico suficientemente claro
    (definan un umbral relativo al máximo posible de correlación).
    """
    barker_signal = generate_barker_signal()
    if len(signal) < len(barker_signal):
        return -1

    correlation = np.correlate(signal, barker_signal, mode="valid")
    peak_idx = int(np.argmax(correlation))
    peak_value = correlation[peak_idx]

    theoretical_max = np.sum(barker_signal ** 2)
    if peak_value < PREAMBLE_THRESHOLD_RATIO * theoretical_max:
        return -1

    return peak_idx + len(barker_signal)


def signal_to_bits(signal: np.ndarray, start_idx: int, n_bits: int) -> list[int]:
    """A partir de start_idx, toma n_bits bloques de SAMPLES_PER_SYMBOL
    muestras cada uno y decide el bit de cada bloque comparando
    goertzel_magnitude(bloque, F_MARK) vs goertzel_magnitude(bloque, F_SPACE).

    Mayor magnitud en F_MARK -> bit 1. Mayor en F_SPACE -> bit 0.
    """
    bits = []
    for i in range(n_bits):
        s = start_idx + i * SAMPLES_PER_SYMBOL
        block = signal[s:s + SAMPLES_PER_SYMBOL]
        if len(block) < SAMPLES_PER_SYMBOL:
            raise ValueError(
                f"señal insuficiente para el símbolo {i}: se esperaban "
                f"{SAMPLES_PER_SYMBOL} muestras, hay {len(block)}"
            )
        mag_mark = goertzel_magnitude(block, F_MARK)
        mag_space = goertzel_magnitude(block, F_SPACE)
        bits.append(1 if mag_mark > mag_space else 0)
    return bits
