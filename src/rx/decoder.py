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
    raise NotImplementedError


def bits_to_byte(bits14: list[int]) -> tuple[int, int]:
    """Decodifica 14 bits (dos bloques Hamming) a un byte completo.

    Devuelve (byte_valor, num_correcciones) para poder acumular
    estadísticas de errores corregidos por mensaje.
    """
    raise NotImplementedError


def bits_to_text(bits: list[int]) -> str:
    """Decodifica la secuencia completa de bits del payload
    (ya sin preámbulo ni campo de longitud) a un string UTF-8.

    Asume que bits es múltiplo de 14. Usa bits_to_byte() repetidamente.
    """
    raise NotImplementedError
