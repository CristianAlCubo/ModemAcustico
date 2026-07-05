# Módem Acústico — MVP (Teoría de la Información, UNAL 2026)

Implementación de un módem acústico simple (texto → audio → texto) usando
BFSK, sincronización con Barker-13 y FEC con Hamming(7,4), para demostrar
empíricamente conceptos de capacidad de canal y control de errores.

## Antes de programar

1. Lean **`docs/PROTOCOL.md`** completo — ahí están todos los valores
   numéricos exactos y la estructura de trama. Es la fuente de verdad.
2. División de trabajo:
   - **Persona A** → `src/tx/` (encoder, modulador, Hamming *encode*)
   - **Persona B** → `src/rx/` (captura, demodulador Goertzel, Hamming *decode*)
3. Las firmas de funciones en los stubs **no se cambian** sin avisar al otro
   (están listadas en `docs/PROTOCOL.md` sección 6).

## Setup

```bash
python -m venv venv
source venv/bin/activate   # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Cómo correr (una vez implementado)

```bash
# Transmitir por parlante
python -m src.tx.transmit "HOLA MUNDO"

# Transmitir a un archivo .wav (para probar sin hardware)
python -m src.tx.transmit "HOLA MUNDO" --wav out/test.wav   # ajustar transmit.py para aceptar este flag

# Recibir desde micrófono
python -m src.rx.receive --duration 6

# Recibir desde un .wav guardado
python -m src.rx.receive --wav out/test.wav
```

## Orden recomendado de implementación

1. `src/tx/encoder.py::hamming74_encode_nibble` y
   `src/rx/decoder.py::hamming74_decode_block` — impleméntenlos en paralelo
   y corran `pytest src/tests/test_hamming.py -v` hasta que pase todo.
   Esto es lo más importante de alinear entre los dos.
2. Resto de `src/tx/encoder.py` y `src/tx/modulator.py` (Persona A)
3. Resto de `src/rx/demodulator.py` y `src/rx/decoder.py` (Persona B)
4. `pytest src/tests/test_integration.py -v` — prueba TX→RX en memoria,
   sin pasar por audio real todavía.
5. Solo cuando el paso 4 pase: probar con `.wav` real (parlante guarda,
   alguien reproduce el archivo, el otro graba) antes de ir a
   parlante→aire→micrófono en vivo.
6. Medición de BER en distintas condiciones (silencio, ruido, distancia)
   y cálculo de capacidad de Shannon teórica vs. tasa lograda — para el
   informe final.

## Estructura del repo

```
acoustic-modem/
├── docs/
│   └── PROTOCOL.md        # especificación completa — LEER PRIMERO
├── src/
│   ├── common/
│   │   └── params.py       # constantes compartidas del protocolo
│   ├── tx/                 # Persona A
│   │   ├── encoder.py
│   │   ├── modulator.py
│   │   └── transmit.py
│   ├── rx/                 # Persona B
│   │   ├── capture.py
│   │   ├── demodulator.py
│   │   ├── decoder.py
│   │   └── receive.py
│   └── tests/
│       ├── test_hamming.py
│       └── test_integration.py
└── requirements.txt
```

## Alcance del MVP

Ver `docs/PROTOCOL.md` sección 7 para lo que está explícitamente fuera de
alcance (y por qué) — útil para la sección de conclusiones/trabajo futuro
del informe.
