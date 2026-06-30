"""
Persona A: punto de entrada para transmitir un mensaje.

Uso:
    python -m src.tx.transmit "HOLA MUNDO"
"""
import sys

from src.tx.encoder import text_to_bytes, build_frame_bits
from src.tx.modulator import bits_to_signal, add_guard_silence, play_signal, save_wav


def transmit(message: str, save_to_wav: str | None = None) -> None:
    payload = text_to_bytes(message)
    bits = build_frame_bits(payload)
    signal = bits_to_signal(bits)
    signal = add_guard_silence(signal)

    if save_to_wav:
        save_wav(signal, save_to_wav)
        print(f"Guardado en {save_to_wav}")
    else:
        print(f"Transmitiendo: {message!r}")
        play_signal(signal)


if __name__ == "__main__":
    msg = sys.argv[1] if len(sys.argv) > 1 else "HOLA MUNDO"
    transmit(msg)
