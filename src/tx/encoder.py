"""
Persona A: codificador de texto -> bits de trama (preámbulo + longitud + payload).

Ver docs/PROTOCOL.md secciones 2 y 3 para la especificación exacta.
Correr tests con: pytest src/tests/test_encoder.py
"""
from src.common.params import BARKER_13, MAX_PAYLOAD_BYTES


def text_to_bytes(text: str) -> bytes:
    """Convierte texto a bytes usando UTF-8.

    Lanza ValueError si supera MAX_PAYLOAD_BYTES.
    """
    raise NotImplementedError


def hamming74_encode_nibble(nibble: int) -> list[int]:
    """Codifica un nibble (4 bits, 0-15) a un bloque Hamming(7,4) de 7 bits.

    Orden de salida: [p1, p2, d1, p3, d2, d3, d4]
    p1 = d1^d2^d4 ; p2 = d1^d3^d4 ; p3 = d2^d3^d4
    Ver docs/PROTOCOL.md sección 3.
    """
    raise NotImplementedError


def hamming74_encode_byte(byte: int) -> list[int]:
    """Codifica un byte completo (0-255) a 14 bits: nibble alto + nibble bajo.

    Usa hamming74_encode_nibble() dos veces.
    """
    raise NotImplementedError


def build_frame_bits(payload: bytes) -> list[int]:
    """Construye la trama completa en bits, lista para modular:

    [preámbulo Barker-13 como +1/-1] + [longitud Hamming] + [payload Hamming]

    OJO: el preámbulo (BARKER_13) usa +1/-1, no 0/1. El modulador
    (bits_to_signal) debe aceptar ambas convenciones o este función debe
    normalizar a 0/1 antes de devolver (decídanlo juntos y document
    -enlo aquí cuando lo implementen).
    """
    raise NotImplementedError
