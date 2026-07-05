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
    if bit not in (0, 1):
        raise ValueError(f"bit debe ser 0 o 1, llegó: {bit}")

    freq = F_MARK if bit == 1 else F_SPACE
    t = np.arange(SAMPLES_PER_SYMBOL) / SAMPLE_RATE
    return AMPLITUDE * np.sin(2 * np.pi * freq * t)


def bits_to_signal(bits: list[int]) -> np.ndarray:
    """Concatena el tono de cada bit en una sola señal de audio (sin gaps)."""
    if len(bits) == 0:
        return np.array([], dtype=np.float64)
    return np.concatenate([bit_to_tone(bit) for bit in bits])


def add_guard_silence(signal: np.ndarray) -> np.ndarray:
    """Agrega GUARD_SILENCE segundos de silencio (ceros) antes y después."""
    guard = np.zeros(int(GUARD_SILENCE * SAMPLE_RATE))
    return np.concatenate([guard, signal, guard])


def save_wav(signal: np.ndarray, path: str) -> None:
    """Guarda la señal como archivo .wav (usar scipy.io.wavfile.write).

    Útil para probar TX->archivo->RX sin pasar por parlante/micrófono real
    (ver checklist en docs/PROTOCOL.md sección 8).
    """
    from scipy.io import wavfile

    if signal.size == 0:
        raise ValueError("No se puede guardar una señal vacía")

    # float32 es suficiente resolución para audio y es lo que espera
    # capture.load_wav (que normaliza según dtype al leer).
    clipped = np.clip(signal, -1.0, 1.0).astype(np.float32)
    wavfile.write(path, SAMPLE_RATE, clipped)


def play_signal(signal: np.ndarray) -> None:
    """Reproduce la señal por el parlante (usar sounddevice.play + .wait())."""
    import sounddevice as sd

    if signal.size == 0:
        raise ValueError("No se puede reproducir una señal vacía")

    clipped = np.clip(signal, -1.0, 1.0).astype(np.float32)
    sd.play(clipped, samplerate=SAMPLE_RATE)
    sd.wait()
