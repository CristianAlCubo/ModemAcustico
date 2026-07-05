"""
Persona B: captura de audio desde el micrófono.

Ver docs/PROTOCOL.md sección 5.
"""
import numpy as np
import sounddevice as sd
from scipy.io import wavfile

from src.common.params import SAMPLE_RATE


def record_audio(duration_s: float) -> np.ndarray:
    """Graba duration_s segundos desde el micrófono por defecto.

    Usar sounddevice.rec(..., samplerate=SAMPLE_RATE, channels=1) + .wait().
    Devolver un array 1D (aplanar si sounddevice devuelve shape (N, 1)).
    """
    n_samples = int(round(duration_s * SAMPLE_RATE))
    audio = sd.rec(n_samples, samplerate=SAMPLE_RATE, channels=1, dtype="float64")
    sd.wait()
    return audio.reshape(-1)


def load_wav(path: str) -> np.ndarray:
    """Carga un .wav guardado por el TX (para probar sin pasar por micrófono real).

    Usar scipy.io.wavfile.read. Validar que el sample rate coincide con
    SAMPLE_RATE; si no, lanzar ValueError (mejor fallar ruidoso que silencioso).
    """
    rate, data = wavfile.read(path)
    if rate != SAMPLE_RATE:
        raise ValueError(
            f"sample rate del wav ({rate}) no coincide con SAMPLE_RATE ({SAMPLE_RATE})"
        )

    if data.ndim > 1:
        data = data[:, 0]

    if np.issubdtype(data.dtype, np.integer):
        data = data.astype(np.float64) / np.iinfo(data.dtype).max
    else:
        data = data.astype(np.float64)

    return data
