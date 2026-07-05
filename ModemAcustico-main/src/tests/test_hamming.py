"""
Tests base para Hamming(7,4). Corran esto seguido mientras implementan:
    pytest src/tests/test_hamming.py -v

Si estos tests pasan, A y B están de acuerdo en el formato del bloque
de 7 bits — eso es lo más importante de verificar ANTES de integrar TX y RX.
"""
import pytest

from src.tx.encoder import hamming74_encode_nibble
from src.rx.decoder import hamming74_decode_block


@pytest.mark.parametrize("nibble", range(16))
def test_encode_decode_no_error(nibble):
    """Sin errores, decodificar lo que se codificó debe dar el mismo nibble."""
    encoded = hamming74_encode_nibble(nibble)
    assert len(encoded) == 7
    decoded, corrected = hamming74_decode_block(encoded)
    assert decoded == nibble
    assert corrected is False


@pytest.mark.parametrize("nibble", range(16))
@pytest.mark.parametrize("flip_pos", range(7))
def test_corrects_single_bit_error(nibble, flip_pos):
    """Hamming(7,4) debe corregir CUALQUIER error de 1 bit en CUALQUIER posición."""
    encoded = hamming74_encode_nibble(nibble)
    corrupted = encoded.copy()
    corrupted[flip_pos] ^= 1  # voltea un bit

    decoded, corrected = hamming74_decode_block(corrupted)
    assert decoded == nibble
    assert corrected is True
