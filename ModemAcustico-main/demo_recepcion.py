"""
Demo interactiva del pipeline RX completo, usando una señal sintética
(mismo truco de src/tests/test_rx_synthetic.py) porque el TX real todavía
no está implementado. Muestra cada etapa de la decodificación paso a paso.

Uso:
    python demo_rx.py "HOLA MUNDO"
    python demo_rx.py "HOLA MUNDO" --wav   # también guarda un .wav (en la carpeta
                                            # temporal del sistema) y lo decodifica
                                            # con src.rx.receive real
    python demo_rx.py "HOLA MUNDO" --noise 0.05   # con ruido de canal
"""
import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.common.params import (
    SAMPLE_RATE, F_MARK, F_SPACE, AMPLITUDE, SAMPLES_PER_SYMBOL,
    GUARD_SILENCE, BARKER_13,
)
from src.rx.demodulator import detect_preamble, signal_to_bits, goertzel_magnitude
from src.rx.decoder import bits_to_byte, bits_to_text
from src.rx.capture import load_wav


# --- mirror de TX, solo para poder generar una señal de prueba (ver
# src/tests/test_rx_synthetic.py para la versión "oficial" de este truco) ---

def _tone(bit):
    freq = F_MARK if bit == 1 else F_SPACE
    t = np.arange(SAMPLES_PER_SYMBOL) / SAMPLE_RATE
    return AMPLITUDE * np.sin(2 * np.pi * freq * t)


def _hamming_encode_nibble(nibble):
    d1, d2, d3, d4 = (nibble >> 3) & 1, (nibble >> 2) & 1, (nibble >> 1) & 1, nibble & 1
    p1, p2, p3 = d1 ^ d2 ^ d4, d1 ^ d3 ^ d4, d2 ^ d3 ^ d4
    return [p1, p2, d1, p3, d2, d3, d4]


def _hamming_encode_byte(byte):
    return _hamming_encode_nibble((byte >> 4) & 0xF) + _hamming_encode_nibble(byte & 0xF)


def build_synthetic_signal(message: str) -> np.ndarray:
    payload = message.encode("utf-8")
    preamble_bits = [1 if s == 1 else 0 for s in BARKER_13]
    length_bits = _hamming_encode_byte(len(payload))
    payload_bits = []
    for b in payload:
        payload_bits += _hamming_encode_byte(b)

    all_bits = preamble_bits + length_bits + payload_bits
    signal = np.concatenate([_tone(b) for b in all_bits])
    guard = np.zeros(int(GUARD_SILENCE * SAMPLE_RATE))
    return np.concatenate([guard, signal, guard])


def receive_verbose(signal: np.ndarray) -> str:
    print(f"[1] Señal recibida: {len(signal)} muestras ({len(signal)/SAMPLE_RATE:.2f} s)")

    start_idx = detect_preamble(signal)
    print(f"[2] Preámbulo detectado en índice: {start_idx}")
    if start_idx == -1:
        raise RuntimeError("No se detectó preámbulo")

    length_bits = signal_to_bits(signal, start_idx, 14)
    length, corr_len = bits_to_byte(length_bits)
    print(f"[3] Bits de longitud: {length_bits}")
    print(f"    -> longitud decodificada: {length} bytes (correcciones Hamming: {corr_len})")

    payload_start = start_idx + 14 * SAMPLES_PER_SYMBOL
    payload_bits = signal_to_bits(signal, payload_start, length * 14)
    print(f"[4] Bits de payload ({len(payload_bits)} bits): {payload_bits}")

    total_corrections = 0
    for i in range(0, len(payload_bits), 14):
        _, c = bits_to_byte(payload_bits[i:i + 14])
        total_corrections += c
    print(f"    -> total correcciones Hamming en payload: {total_corrections}")

    text = bits_to_text(payload_bits)
    print(f"[5] Texto decodificado: {text!r}")
    return text


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("message", nargs="?", default="HOLA MUNDO")
    parser.add_argument(
        "--wav", action="store_true",
        help="guardar la señal sintética en un .wav (carpeta temporal del "
             "sistema) y decodificarla desde ahí en vez de en memoria",
    )
    parser.add_argument("--noise", type=float, default=0.0, help="desviación estándar de ruido gaussiano a inyectar")
    args = parser.parse_args()

    print(f"=== Generando señal sintética para: {args.message!r} ===\n")
    signal = build_synthetic_signal(args.message)

    if args.noise > 0:
        rng = np.random.default_rng(42)
        signal = signal + rng.normal(0, args.noise, size=signal.shape)
        print(f"(ruido gaussiano inyectado, std={args.noise})\n")

    if args.wav:
        with tempfile.NamedTemporaryFile(prefix="demo_rx_", suffix=".wav", delete=False) as f:
            wav_path = f.name
        wavfile.write(wav_path, SAMPLE_RATE, signal.astype(np.float32))
        print(f"Guardado en {wav_path}\n")
        print("=== Decodificando desde el .wav con src.rx.capture.load_wav ===\n")
        signal = load_wav(wav_path)

    print("=== Decodificación paso a paso ===\n")
    receive_verbose(signal)
