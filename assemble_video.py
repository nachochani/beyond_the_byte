
import subprocess
import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parent


# ==========================================
# ARGUMENTOS
# ==========================================

parser = argparse.ArgumentParser()

parser.add_argument("scene_name")

parser.add_argument(
    "--episode",
    default="001_bluetooth"
)

parser.add_argument(
    "--quality",
    choices=["preview", "full_hd"],
    default="preview"
)

options = parser.parse_args()


# ==========================================
# CONFIGURACION
# ==========================================

RENDERS = (
    ROOT / "episodes" /
    options.episode / "renders"
)

OUTPUT = (
    RENDERS / "full_hd"
    if options.quality == "full_hd"
    else RENDERS
)

FRAMES = OUTPUT / f"{options.scene_name}_frames"

VIDEO = OUTPUT / f"{options.scene_name}.mp4"


# ==========================================
# VALIDAR FOTOGRAMAS
# ==========================================

if not FRAMES.exists():
    raise FileNotFoundError(FRAMES)

images = sorted(
    FRAMES.glob("frame_*.png")
)

if not images:
    raise ValueError(
        "No se encontraron fotogramas"
    )

for i, image in enumerate(images, start=1):

    expected = f"frame_{i:04d}.png"

    if image.name != expected or image.stat().st_size == 0:

        raise ValueError(
            f"Fotograma faltante o invalido: {expected}"
        )


# ==========================================
# GENERAR VIDEO
# ==========================================

command = [
    "ffmpeg",
    "-y",
    "-framerate", "30",
    "-start_number", "1",
    "-i", str(FRAMES / "frame_%04d.png"),

    "-frames:v", str(len(images)),

    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "16",

    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",

    str(VIDEO)
]

subprocess.run(
    command,
    check=True
)


print("\n" + "=" * 50)
print("VIDEO GENERADO CORRECTAMENTE")
print("=" * 50)

print(f"Escena: {options.scene_name}")
print(f"Calidad: {options.quality}")
print(f"Fotogramas: {len(images)}")
print(f"Archivo: {VIDEO}")
