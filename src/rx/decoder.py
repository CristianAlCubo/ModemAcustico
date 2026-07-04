"""
Persona B: decodificación — bits -> Hamming corregido -> texto.

Ver docs/PROTOCOL.md sección 3.
"""


def hamming74_decode_block(bits7: list[int]) -> tuple[int, bool]:
    """Decodifica un bloque de 7 bits [p1,p2,d1,p3,d2,d3,d4] a un nibble (0-15).

    Calcula el síndrome (s1,s2,s3) con las mismas paridades que el encoder
    (ver docs/PROTOCOL.md sección 3). Si el síndrome != 0, indica la
    posición del bit erróneo (1-7); corregirlo antes de extraer el nibble.

    Devuelve (nibble_corregido, hubo_correccion: bool) — el booleano sirve
    para calcular estadísticas de BER/errores corregidos en las pruebas.
    """
    b = list(bits7)
    s1 = b[0] ^ b[2] ^ b[4] ^ b[6]
    s2 = b[1] ^ b[2] ^ b[5] ^ b[6]
    s3 = b[3] ^ b[4] ^ b[5] ^ b[6]
    error_pos = s1 * 1 + s2 * 2 + s3 * 4

    corrected = error_pos != 0
    if corrected:
        b[error_pos - 1] ^= 1

    d1, d2, d3, d4 = b[2], b[4], b[5], b[6]
    nibble = (d1 << 3) | (d2 << 2) | (d3 << 1) | d4
    return nibble, corrected


def bits_to_byte(bits14: list[int]) -> tuple[int, int]:
    """Decodifica 14 bits (dos bloques Hamming) a un byte completo.

    Devuelve (byte_valor, num_correcciones) para poder acumular
    estadísticas de errores corregidos por mensaje.
    """
    high, corrected_high = hamming74_decode_block(bits14[:7])
    low, corrected_low = hamming74_decode_block(bits14[7:])
    byte_value = (high << 4) | low
    return byte_value, int(corrected_high) + int(corrected_low)


def bits_to_text(bits: list[int]) -> str:
    """Decodifica la secuencia completa de bits del payload
    (ya sin preámbulo ni campo de longitud) a un string UTF-8.

    Asume que bits es múltiplo de 14. Usa bits_to_byte() repetidamente.
    """
    byte_values = []
    for i in range(0, len(bits), 14):
        byte_value, _ = bits_to_byte(bits[i:i + 14])
        byte_values.append(byte_value)
    return bytes(byte_values).decode("utf-8")
