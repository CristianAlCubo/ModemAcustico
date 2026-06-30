"""
Persona A: modulador BFSK — bits -> señal de audio (numpy array).

Ver docs/PROTOCOL.md secciones 1 y 4.
"""
import numpy as np

from src.common.params import (
    SAMPLE_RATE, F_SPACE, F_MARK, SYMBOL_DURATION,
    AMPLITUDE, GUARD_SILENCE, SAMPLES_PER_SYMBOL,
)


def bit_to_tone(bit: int) -> np.ndarray:
    """Genera SAMPLES_PER_SYMBOL muestras de un tono puro:
    F_MARK si bit==1, F_SPACE si bit==0.

    Usar np.sin(2*pi*f*t) con t = np.arange(SAMPLES_PER_SYMBOL) / SAMPLE_RATE,
    multiplicado por AMPLITUDE.
    """
    raise NotImplementedError


def bits_to_signal(bits: list[int]) -> np.ndarray:
    """Concatena el tono de cada bit en una sola señal de audio (sin gaps)."""
    raise NotImplementedError


def add_guard_silence(signal: np.ndarray) -> np.ndarray:
    """Agrega GUARD_SILENCE segundos de silencio (ceros) antes y después."""
    raise NotImplementedError


def save_wav(signal: np.ndarray, path: str) -> None:
    """Guarda la señal como archivo .wav (usar scipy.io.wavfile.write).

    Útil para probar TX->archivo->RX sin pasar por parlante/micrófono real
    (ver checklist en docs/PROTOCOL.md sección 8).
    """
    raise NotImplementedError


def play_signal(signal: np.ndarray) -> None:
    """Reproduce la señal por el parlante (usar sounddevice.play + .wait())."""
    raise NotImplementedError
