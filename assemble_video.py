
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "episodes" / "001_bluetooth" / "renders"

if len(sys.argv) != 2:
    raise ValueError("Debes indicar el nombre de la escena")

scene_name = sys.argv[1]

FRAMES = OUTPUT / f"{scene_name}_frames"
VIDEO = OUTPUT / f"{scene_name}.mp4"

if not FRAMES.exists():
    raise FileNotFoundError(FRAMES)

# Obtener fotogramas
images = sorted(FRAMES.glob("frame_*.png"))

if not images:
    raise ValueError("No se encontraron fotogramas")

# Verificar continuidad
for i, image in enumerate(images, start=1):

    expected = f"frame_{i:04d}.png"

    if image.name != expected or image.stat().st_size == 0:
        raise ValueError(f"Fotograma faltante o invalido: {expected}")

# Generar video
command = [
    "ffmpeg",
    "-y",
    "-framerate", "30",
    "-start_number", "1",
    "-i", str(FRAMES / "frame_%04d.png"),
    "-frames:v", str(len(images)),
    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    str(VIDEO)
]

subprocess.run(command, check=True)

print("Video generado correctamente:")
print(VIDEO)
