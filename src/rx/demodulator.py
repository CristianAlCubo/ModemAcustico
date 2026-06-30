"""
Persona B: demodulación — señal de audio -> bits.

Ver docs/PROTOCOL.md secciones 4 y 5.
"""
import numpy as np

from src.common.params import (
    SAMPLE_RATE, F_SPACE, F_MARK, SAMPLES_PER_SYMBOL, BARKER_13,
)


def goertzel_magnitude(samples: np.ndarray, target_freq: float) -> float:
    """Algoritmo de Goertzel: magnitud de la componente target_freq en samples.

    samples debe tener largo SAMPLES_PER_SYMBOL.
    Referencia: cualquier implementación estándar de Goertzel de una sola
    frecuencia (no hace falta usar FFT completa).
    """
    raise NotImplementedError


def generate_barker_signal() -> np.ndarray:
    """Genera la forma de onda esperada del preámbulo Barker-13
    (mismo BFSK que usa el TX) para usarla como referencia de correlación.

    Reutilizar la misma lógica de tono que src/tx/modulator.bit_to_tone,
    pero OJO: BARKER_13 usa +1/-1, hay que mapear +1->F_MARK, -1->F_SPACE.
    """
    raise NotImplementedError


def detect_preamble(signal: np.ndarray) -> int:
    """Encuentra el índice de muestra donde TERMINA el preámbulo
    (es decir, donde empieza el primer símbolo de datos).

    Usar np.correlate(signal, barker_signal, mode='valid') y buscar el
    pico. Devolver -1 si no se encuentra un pico suficientemente claro
    (definan un umbral relativo al máximo posible de correlación).
    """
    raise NotImplementedError


def signal_to_bits(signal: np.ndarray, start_idx: int, n_bits: int) -> list[int]:
    """A partir de start_idx, toma n_bits bloques de SAMPLES_PER_SYMBOL
    muestras cada uno y decide el bit de cada bloque comparando
    goertzel_magnitude(bloque, F_MARK) vs goertzel_magnitude(bloque, F_SPACE).

    Mayor magnitud en F_MARK -> bit 1. Mayor en F_SPACE -> bit 0.
    """
    raise NotImplementedError
