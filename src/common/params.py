"""
Parámetros compartidos del protocolo acústico.

IMPORTANTE: Estos valores son la implementación literal de docs/PROTOCOL.md
sección 1. NO los cambien sin actualizar ese documento y avisar al otro.
"""

# --- Audio / muestreo ---
SAMPLE_RATE = 44100          # Hz

# --- Frecuencias BFSK ---
F_SPACE = 1200                # Hz -> bit 0
F_MARK = 2200                 # Hz -> bit 1

# --- Temporización ---
SYMBOL_DURATION = 0.05        # segundos por símbolo (20 baud)
GUARD_SILENCE = 0.3           # segundos de silencio antes/después de la trama

# --- Amplitud ---
AMPLITUDE = 0.7               # rango -1.0 a 1.0, evita clipping

# --- Preámbulo Barker-13 ---
# +1 -> tono F_MARK, -1 -> tono F_SPACE
BARKER_13 = [1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1]

# --- Límites del MVP ---
MAX_PAYLOAD_BYTES = 255       # 1 byte de longitud sin codificar

# --- Derivados (no editar a mano, se calculan solos) ---
SAMPLES_PER_SYMBOL = int(SAMPLE_RATE * SYMBOL_DURATION)
