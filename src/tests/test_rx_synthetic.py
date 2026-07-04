"""
Arnés de pruebas SINTÉTICAS para el lado RX (Persona B), independiente de
que src/tx/ esté implementado.

IMPORTANTE: las funciones _mirror_* de este archivo son una réplica local
de la lógica de TX (fórmula de tono BFSK y Hamming(7,4) encoder) escrita
SOLO para poder construir señales de prueba con bits conocidos. NO son el
código real de Persona A y NO deben usarse ni importarse desde src/rx/.
Cuando TX esté implementado, test_hamming.py y test_integration.py son la
fuente de verdad real de la integración cruzada; este archivo se conserva
como suite de regresión rápida para RX (no depende de hardware ni de TX).
"""
import numpy as np
import pytest
from scipy.io import wavfile

from src.common.params import (
    SAMPLE_RATE, F_MARK, F_SPACE, AMPLITUDE, SAMPLES_PER_SYMBOL,
    GUARD_SILENCE, BARKER_13,
)
from src.rx.demodulator import goertzel_magnitude, detect_preamble, signal_to_bits
from src.rx.decoder import hamming74_decode_block, bits_to_byte, bits_to_text
from src.rx.capture import load_wav


# ---------------------------------------------------------------------------
# MIRROR de TX — solo para pruebas, ver docstring del módulo
# ---------------------------------------------------------------------------

def _mirror_tone(bit: int) -> np.ndarray:
    freq = F_MARK if bit == 1 else F_SPACE
    t = np.arange(SAMPLES_PER_SYMBOL) / SAMPLE_RATE
    return AMPLITUDE * np.sin(2 * np.pi * freq * t)


def _mirror_bits_to_signal(bits: list[int]) -> np.ndarray:
    return np.concatenate([_mirror_tone(b) for b in bits])


def _mirror_add_guard_silence(signal: np.ndarray) -> np.ndarray:
    guard = np.zeros(int(GUARD_SILENCE * SAMPLE_RATE))
    return np.concatenate([guard, signal, guard])


def _mirror_hamming74_encode_nibble(nibble: int) -> list[int]:
    d1 = (nibble >> 3) & 1
    d2 = (nibble >> 2) & 1
    d3 = (nibble >> 1) & 1
    d4 = nibble & 1
    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p3 = d2 ^ d3 ^ d4
    return [p1, p2, d1, p3, d2, d3, d4]


def _mirror_hamming74_encode_byte(byte: int) -> list[int]:
    high, low = (byte >> 4) & 0xF, byte & 0xF
    return _mirror_hamming74_encode_nibble(high) + _mirror_hamming74_encode_nibble(low)


def _mirror_build_frame_bits(payload: bytes) -> list[int]:
    preamble_bits = [1 if s == 1 else 0 for s in BARKER_13]
    length_bits = _mirror_hamming74_encode_byte(len(payload))
    payload_bits = []
    for byte in payload:
        payload_bits += _mirror_hamming74_encode_byte(byte)
    return preamble_bits + length_bits + payload_bits


def _build_synthetic_frame(message: str) -> np.ndarray:
    payload = message.encode("utf-8")
    bits = _mirror_build_frame_bits(payload)
    signal = _mirror_bits_to_signal(bits)
    return _mirror_add_guard_silence(signal)


# ---------------------------------------------------------------------------
# Goertzel
# ---------------------------------------------------------------------------

def test_goertzel_detects_correct_frequency():
    tone_mark = _mirror_tone(1)
    mag_mark_at_mark = goertzel_magnitude(tone_mark, F_MARK)
    mag_space_at_mark = goertzel_magnitude(tone_mark, F_SPACE)
    assert mag_mark_at_mark > 10 * mag_space_at_mark

    tone_space = _mirror_tone(0)
    mag_space_at_space = goertzel_magnitude(tone_space, F_SPACE)
    mag_mark_at_space = goertzel_magnitude(tone_space, F_MARK)
    assert mag_space_at_space > 10 * mag_mark_at_space


# ---------------------------------------------------------------------------
# Preámbulo + pipeline completo (sin errores)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("message", ["", "A", "HOLA", "HOLA MUNDO", "Test 123"])
def test_round_trip_synthetic_no_errors(message):
    signal = _build_synthetic_frame(message)

    start_idx = detect_preamble(signal)
    assert start_idx != -1

    length_bits = signal_to_bits(signal, start_idx, 14)
    length, corr = bits_to_byte(length_bits)
    assert length == len(message.encode("utf-8"))
    assert corr == 0

    payload_start = start_idx + 14 * SAMPLES_PER_SYMBOL
    payload_bits = signal_to_bits(signal, payload_start, length * 14)
    recovered = bits_to_text(payload_bits)
    assert recovered == message


def test_detect_preamble_returns_exact_boundary():
    signal = _build_synthetic_frame("HOLA")
    start_idx = detect_preamble(signal)
    guard_samples = int(GUARD_SILENCE * SAMPLE_RATE)
    assert start_idx == guard_samples + 13 * SAMPLES_PER_SYMBOL


def test_detect_preamble_no_signal_returns_minus_one():
    silence = np.zeros(5 * SAMPLES_PER_SYMBOL)
    assert detect_preamble(silence) == -1


# ---------------------------------------------------------------------------
# Corrección de 1 bit de error por bloque de 7 (a nivel de bits, no de audio)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("message", ["HOLA", "Test 123"])
def test_decoder_corrects_one_bit_error_per_block(message):
    payload = message.encode("utf-8")
    clean_bits = []
    for byte in payload:
        clean_bits += _mirror_hamming74_encode_byte(byte)

    corrupted_bits = clean_bits.copy()
    for block_start in range(0, len(corrupted_bits), 7):
        corrupted_bits[block_start] ^= 1  # flip del primer bit (p1) de cada bloque

    recovered = bits_to_text(corrupted_bits)
    assert recovered == message

    for block_start in range(0, len(corrupted_bits), 7):
        _, corrected = hamming74_decode_block(corrupted_bits[block_start:block_start + 7])
        assert corrected is True


# ---------------------------------------------------------------------------
# capture.load_wav
# ---------------------------------------------------------------------------

def test_load_wav_roundtrip(tmp_path):
    t = np.arange(SAMPLES_PER_SYMBOL) / SAMPLE_RATE
    signal = (AMPLITUDE * np.sin(2 * np.pi * F_MARK * t)).astype(np.float32)

    wav_path = tmp_path / "synthetic.wav"
    wavfile.write(str(wav_path), SAMPLE_RATE, signal)

    loaded = load_wav(str(wav_path))
    np.testing.assert_allclose(loaded, signal, atol=1e-6)


def test_load_wav_wrong_sample_rate_raises(tmp_path):
    signal = np.zeros(1000, dtype=np.float32)
    wav_path = tmp_path / "bad_rate.wav"
    wavfile.write(str(wav_path), 8000, signal)

    with pytest.raises(ValueError):
        load_wav(str(wav_path))
