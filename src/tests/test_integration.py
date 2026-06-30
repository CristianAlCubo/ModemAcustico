"""
Test de integración: TX -> señal -> RX, sin pasar por audio real
(simulación pura en memoria). Es el primer test que debe pasar antes
de probar con parlante/micrófono de verdad.

Correr con: pytest src/tests/test_integration.py -v
"""
import pytest

from src.tx.encoder import text_to_bytes, build_frame_bits
from src.tx.modulator import bits_to_signal, add_guard_silence
from src.rx.demodulator import detect_preamble, signal_to_bits
from src.common.params import BARKER_13


@pytest.mark.parametrize("message", ["HOLA", "HOLA MUNDO", "A", "Test 123"])
def test_round_trip_no_noise(message):
    """Mensaje codificado y modulado, luego demodulado y decodificado,
    debe recuperar el mensaje original exacto (sin ruido en el canal)."""
    from src.rx.decoder import bits_to_byte, bits_to_text
    from src.common.params import SAMPLES_PER_SYMBOL

    payload = text_to_bytes(message)
    bits = build_frame_bits(payload)
    signal = bits_to_signal(bits)
    signal = add_guard_silence(signal)

    start_idx = detect_preamble(signal)
    assert start_idx != -1, "No se detectó el preámbulo"

    length_bits = signal_to_bits(signal, start_idx, 14)
    length, _ = bits_to_byte(length_bits)
    assert length == len(payload)

    payload_start = start_idx + 14 * SAMPLES_PER_SYMBOL
    payload_bits = signal_to_bits(signal, payload_start, length * 14)
    recovered = bits_to_text(payload_bits)

    assert recovered == message
