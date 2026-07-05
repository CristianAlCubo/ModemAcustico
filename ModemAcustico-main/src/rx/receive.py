"""
Persona B: punto de entrada para recibir un mensaje.

Uso:
    python -m src.rx.receive                  # graba en vivo del micrófono
    python -m src.rx.receive --wav msg.wav     # lee de un .wav (para debug sin audio real)
"""
import argparse

from src.common.params import SAMPLES_PER_SYMBOL
from src.rx.capture import record_audio, load_wav
from src.rx.demodulator import detect_preamble, signal_to_bits
from src.rx.decoder import bits_to_byte, bits_to_text


def receive(signal) -> str:
    start_idx = detect_preamble(signal)
    if start_idx == -1:
        raise RuntimeError("No se detectó preámbulo — revisar volumen/ruido/distancia")

    # 1 byte de longitud = 14 bits codificados
    length_bits = signal_to_bits(signal, start_idx, 14)
    length, _ = bits_to_byte(length_bits)

    payload_start = start_idx + 14 * SAMPLES_PER_SYMBOL
    payload_bits = signal_to_bits(signal, payload_start, length * 14)

    return bits_to_text(payload_bits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--wav", default=None, help="leer de un .wav en vez de grabar")
    parser.add_argument("--duration", type=float, default=5.0, help="segundos a grabar")
    args = parser.parse_args()

    signal = load_wav(args.wav) if args.wav else record_audio(args.duration)
    mensaje = receive(signal)
    print(f"Mensaje recibido: {mensaje!r}")
