# PROTOCOLO.md — Especificación del Módem Acústico (MVP)

> **Este documento es la fuente de verdad.** Si TX y RX no coinciden con estos
> números exactos, el sistema no va a funcionar y van a perder horas
> depurando algo que era solo un desacuerdo de spec. Antes de programar,
> ambos deben leer y aceptar este documento. Si algo necesita cambiar,
> se cambia aquí primero y se avisa al otro.

---

## 1. Parámetros físicos de la señal

| Parámetro | Valor | Justificación |
|---|---|---|
| Frecuencia de muestreo (`SAMPLE_RATE`) | **44100 Hz** | Estándar de audio, soportado por cualquier parlante/micrófono/laptop sin drivers especiales |
| Frecuencia de "espacio" (bit 0) — `F_SPACE` | **1200 Hz** | Valores clásicos tipo Bell 202, bien separados, dentro del rango lineal de parlantes/mics baratos |
| Frecuencia de "marca" (bit 1) — `F_MARK` | **2200 Hz** | Separación de 1000 Hz: suficiente para distinguir con Goertzel sin que el ruido ambiente (graves) interfiera |
| Duración de símbolo (`SYMBOL_DURATION`) | **0.05 s** (50 ms) → **20 baud** | Velocidad conservadora para asegurar robustez en el MVP. Se puede bajar a 20-30 ms en una iteración posterior si el BER es bueno |
| Amplitud de la señal | **0.7** (rango -1.0 a 1.0) | Evita clipping/saturación del DAC del parlante |
| Silencio de guarda (antes/después de transmitir) | **0.3 s** | Evita que el RX empiece a capturar a mitad de un click/pop del hardware |

```python
# Estos valores van literalmente en src/common/params.py — NO se reinterpretan
SAMPLE_RATE = 44100
F_SPACE = 1200      # bit 0
F_MARK = 2200        # bit 1
SYMBOL_DURATION = 0.05
AMPLITUDE = 0.7
GUARD_SILENCE = 0.3
```

---

## 2. Estructura de la trama (frame)

Orden de transmisión, de izquierda a derecha, **MSB primero** en cada byte:

```
[ SILENCIO GUARDA ] [ PREÁMBULO BARKER-13 ] [ LONGITUD (1 byte, Hamming) ] [ PAYLOAD (N bytes, Hamming) ] [ SILENCIO GUARDA ]
```

### 2.1 Preámbulo — Barker-13
Secuencia fija (no cambia nunca, está hardcodeada en ambos lados):

```
+1 +1 +1 +1 +1 -1 -1 +1 +1 -1 +1 -1 +1
```

Se transmite como BFSK normal: `+1` → tono `F_MARK`, `-1` → tono `F_SPACE`.
Cada símbolo dura `SYMBOL_DURATION`, igual que los datos.

**Por qué Barker-13 y no otra cosa:** tiene autocorrelación con un pico muy
marcado y lóbulos laterales bajos (máx ±1), lo que facilita detectar
"aquí empieza el mensaje" incluso con ruido de fondo, sin necesitar
hardware especial.

### 2.2 Campo de longitud
1 byte sin codificar = número de bytes del payload (antes de Hamming).
Como todo byte que viaja por el canal, se codifica con Hamming(7,4)
(ver sección 3) → ocupa 2 bloques de 7 bits = 14 bits en el aire.

Límite del MVP: **máximo 255 bytes de payload** (suficiente para el mensaje
de prueba tipo "HOLA MUNDO").

### 2.3 Payload
El texto se codifica a bytes con **UTF-8**, y cada byte se pasa por
Hamming(7,4) (sección 3) antes de modular.

---

## 3. Codificación de canal — Hamming(7,4)

Cada **byte** (8 bits) se parte en **dos nibbles** de 4 bits (nibble alto,
nibble bajo). Cada nibble `(d1 d2 d3 d4)` se codifica a 7 bits según el
Hamming(7,4) estándar:

```
Posiciones (1-indexed):  1  2  3  4  5  6  7
Contenido:                p1 p2 d1 p3 d2 d3 d4

p1 = d1 ^ d2 ^ d4
p2 = d1 ^ d3 ^ d4
p3 = d2 ^ d3 ^ d4
```

El receptor recalcula el síndrome `(s1, s2, s3)` con las mismas paridades;
si el síndrome ≠ 0, indica la **posición** del bit erróneo (1-7) y se
corrige invirtiéndolo (corrige 1 bit por bloque de 7).

- 1 byte → 2 nibbles → **14 bits en el aire** por cada byte de datos.
- Tasa de código: 4/7 (~57%) — es el precio de la robustez, y es
  justamente el punto a discutir en el informe (redundancia vs. tasa útil,
  comparado con el límite de Shannon).

---

## 4. Orden de bits → símbolos

Cada bit codificado se transmite como **un símbolo BFSK**:
- bit `1` → tono continuo a `F_MARK` durante `SYMBOL_DURATION`
- bit `0` → tono continuo a `F_SPACE` durante `SYMBOL_DURATION`

Sin solapamiento ni gap entre símbolos (back-to-back), salvo el silencio
de guarda al inicio/fin de la trama completa.

---

## 5. Demodulación (lado RX)

- Detección de preámbulo: correlación cruzada de la señal capturada contra
  la forma de onda esperada del Barker-13 (no contra la secuencia de bits
  cruda — contra el audio ya modulado). El pico de correlación marca el
  inicio del primer símbolo de datos.
- Demodulación de cada símbolo: **algoritmo de Goertzel** evaluado en
  `F_MARK` y `F_SPACE` sobre la ventana de `SYMBOL_DURATION` muestras;
  se decide el bit comparando cuál de las dos magnitudes es mayor
  (decisión por energía relativa, no por umbral absoluto — así se adapta
  mejor a distintos volúmenes).

---

## 6. Interfaces de función (contrato entre A y B)

Para que ambos puedan trabajar en paralelo sin pisarse, estas son las
firmas que **no deben cambiar** sin avisar al otro (ya están como stubs
en el repo):

```python
# src/tx/encoder.py   (Persona A)
def text_to_bytes(text: str) -> bytes: ...
def hamming74_encode_byte(byte: int) -> list[int]: ...        # devuelve 14 bits
def build_frame_bits(payload: bytes) -> list[int]: ...        # preámbulo + longitud + payload, todo en bits

# src/tx/modulator.py   (Persona A)
def bits_to_signal(bits: list[int]) -> np.ndarray: ...        # BFSK puro
def add_guard_silence(signal: np.ndarray) -> np.ndarray: ...

# src/rx/capture.py   (Persona B)
def record_audio(duration_s: float) -> np.ndarray: ...

# src/rx/demodulator.py   (Persona B)
def detect_preamble(signal: np.ndarray) -> int: ...           # devuelve índice de inicio
def goertzel_magnitude(samples: np.ndarray, target_freq: float) -> float: ...
def signal_to_bits(signal: np.ndarray, start_idx: int, n_bits: int) -> list[int]: ...

# src/rx/decoder.py   (Persona B)
def hamming74_decode_block(bits7: list[int]) -> tuple[int, bool]: ...  # (nibble corregido, hubo_error_corregido)
def bits_to_text(bits: list[int]) -> str: ...
```

Todas estas funciones ya están como stubs con docstrings en el repo
(`src/tx/` y `src/rx/`), con sus tests básicos en `src/tests/`.

---

## 7. Qué NO está en el MVP (alcance explícito)

Para el informe — esto se documenta como "trabajo futuro", no como omisión:

- Sin ecualización de canal ni estimación de multipath
- Sin chirps LFM (se usa Barker-13, más simple)
- Sin Reed-Solomon ni códigos convolucionales (solo Hamming(7,4))
- Sin adaptación dinámica de tasa/frecuencias según SNR
- Canal de prueba: aire, mismo cuarto, distancia corta controlada

---

## 8. Checklist antes de la primera integración

- [ ] Ambos tienen `src/common/params.py` con los valores exactos de la sección 1
- [ ] A puede generar un .wav del mensaje de prueba y reproducirlo en parlante
- [ ] B puede grabar audio y guardarlo en .wav para inspección manual
- [ ] Probar primero TX→archivo .wav→RX (sin pasar por aire) para aislar bugs de DSP de bugs de hardware/micrófono
- [ ] Solo después de que el .wav→RX funcione, probar parlante→aire→micrófono
