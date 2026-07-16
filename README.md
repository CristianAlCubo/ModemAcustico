# Módem Acústico — MVP (Teoría de la Información, UNAL 2026)

Implementación de un módem acústico simple (texto → audio → texto) usando
BFSK, sincronización con Barker-13 y FEC con Hamming(7,4).

## Setup

```bash
python -m venv venv
source venv/bin/activate   # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución
```bash
# Transmitir por parlante
python -m src.tx.transmit "HOLA MUNDO"

# Transmitir a un archivo .wav
python -m src.tx.transmit "HOLA MUNDO" --wav out/test.wav

# Recibir desde micrófono
python -m src.rx.receive --duration 6

# Recibir desde un .wav guardado
python -m src.rx.receive --wav out/test.wav
```

## Estructura del repo

```
acoustic-modem/
├── src/
│   ├── common/
│   │   └── params.py       # constantes compartidas del protocolo
│   ├── tx/                 # Transmisión
│   │   ├── encoder.py
│   │   ├── modulator.py
│   │   └── transmit.py
│   ├── rx/                 # Recepcion
│   │   ├── capture.py
│   │   ├── demodulator.py
│   │   ├── decoder.py
│   │   └── receive.py
│   └── tests/
│       ├── test_hamming.py
│       └── test_integration.py
└── requirements.txt
```
