
from kokoro import KPipeline
import soundfile as sf
import numpy as np
from pathlib import Path

# Configuración de la voz
VOICE = "am_michael"
SPEED = 0.95
SAMPLE_RATE = 24000

# Carpeta del episodio
episode = Path("episodes/001_bluetooth")

# Leer el guion
text = (episode / "script.txt").read_text(
    encoding="utf-8"
)

# Eliminar saltos de línea innecesarios
text = " ".join(text.split())

# Inicializar Kokoro
pipeline = KPipeline(
    lang_code="a",
    device="cpu"
)

# Generar la narración
segments = []

for _, _, audio in pipeline(
    text,
    voice=VOICE,
    speed=SPEED
):
    segments.append(np.asarray(audio))

# Unir los segmentos
full_audio = np.concatenate(segments)

# Guardar el audio
output = episode / "narration.wav"

sf.write(output, full_audio, SAMPLE_RATE)

# Calcular duración
duration = len(full_audio) / SAMPLE_RATE

print(f"Audio generado: {output}")
print(f"Duracion: {duration:.2f} segundos")
