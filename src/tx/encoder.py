"""
Persona A: codificador de texto -> bits de trama (preámbulo + longitud + payload).

Ver docs/PROTOCOL.md secciones 2 y 3 para la especificación exacta.
Correr tests con: pytest src/tests/test_hamming.py src/tests/test_integration.py -v
"""
from src.common.params import BARKER_13, MAX_PAYLOAD_BYTES


def text_to_bytes(text: str) -> bytes:
    """Convierte texto a bytes usando UTF-8.

    Lanza ValueError si supera MAX_PAYLOAD_BYTES.
    """
    encoded = text.encode("utf-8")
    if len(encoded) > MAX_PAYLOAD_BYTES:
        raise ValueError(
            f"El mensaje ocupa {len(encoded)} bytes en UTF-8, "
            f"máximo permitido es MAX_PAYLOAD_BYTES={MAX_PAYLOAD_BYTES}"
        )
    return encoded


def hamming74_encode_nibble(nibble: int) -> list[int]:
    """Codifica un nibble (4 bits, 0-15) a un bloque Hamming(7,4) de 7 bits.

    Orden de salida: [p1, p2, d1, p3, d2, d3, d4]
    p1 = d1^d2^d4 ; p2 = d1^d3^d4 ; p3 = d2^d3^d4
    Ver docs/PROTOCOL.md sección 3.
    """
    if not (0 <= nibble <= 15):
        raise ValueError(f"nibble debe estar en [0,15], llegó: {nibble}")

    d1 = (nibble >> 3) & 1
    d2 = (nibble >> 2) & 1
    d3 = (nibble >> 1) & 1
    d4 = nibble & 1

    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p3 = d2 ^ d3 ^ d4

    return [p1, p2, d1, p3, d2, d3, d4]


def hamming74_encode_byte(byte: int) -> list[int]:
    """Codifica un byte completo (0-255) a 14 bits: nibble alto + nibble bajo.

    Usa hamming74_encode_nibble() dos veces.
    """
    if not (0 <= byte <= 255):
        raise ValueError(f"byte debe estar en [0,255], llegó: {byte}")

    high_nibble = (byte >> 4) & 0xF
    low_nibble = byte & 0xF

    return hamming74_encode_nibble(high_nibble) + hamming74_encode_nibble(low_nibble)


def build_frame_bits(payload: bytes) -> list[int]:
    """Construye la trama completa en bits, lista para modular:

    [preámbulo Barker-13, normalizado a 0/1] + [longitud Hamming, 14 bits]
    + [payload Hamming, len(payload)*14 bits]

    El preámbulo (BARKER_13, en params.py) usa +1/-1 como convención de
    documentación/correlación en docs/PROTOCOL.md, pero de cara al
    modulador (bits_to_signal) se normaliza aquí a 0/1: +1 -> 1 (F_MARK),
    -1 -> 0 (F_SPACE). Así bits_to_signal solo necesita entender 0/1,
    igual que para el resto de la trama.

    El campo de longitud es 1 byte SIN codificar (número de bytes del
    payload) que se pasa por hamming74_encode_byte igual que cualquier
    otro byte del canal -> ocupa 14 bits en el aire (ver PROTOCOL.md 2.2).

    Lanza ValueError si len(payload) > MAX_PAYLOAD_BYTES.
    """
    if len(payload) > MAX_PAYLOAD_BYTES:
        raise ValueError(
            f"payload de {len(payload)} bytes excede MAX_PAYLOAD_BYTES="
            f"{MAX_PAYLOAD_BYTES}"
        )

    preamble_bits = [1 if symbol == 1 else 0 for symbol in BARKER_13]
    length_bits = hamming74_encode_byte(len(payload))

    payload_bits: list[int] = []
    for byte_value in payload:
        payload_bits.extend(hamming74_encode_byte(byte_value))

    return preamble_bits + length_bits + payload_bits
