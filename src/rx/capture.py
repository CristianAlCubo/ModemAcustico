"""
Persona B: captura de audio desde el micrófono.

Ver docs/PROTOCOL.md sección 5.
"""
import numpy as np

from src.common.params import SAMPLE_RATE


def record_audio(duration_s: float) -> np.ndarray:
    """Graba duration_s segundos desde el micrófono por defecto.

    Usar sounddevice.rec(..., samplerate=SAMPLE_RATE, channels=1) + .wait().
    Devolver un array 1D (aplanar si sounddevice devuelve shape (N, 1)).
    """
    raise NotImplementedError


def load_wav(path: str) -> np.ndarray:
    """Carga un .wav guardado por el TX (para probar sin pasar por micrófono real).

    Usar scipy.io.wavfile.read. Validar que el sample rate coincide con
    SAMPLE_RATE; si no, lanzar ValueError (mejor fallar ruidoso que silencioso).
    """
    raise NotImplementedError
