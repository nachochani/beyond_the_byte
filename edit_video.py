
import sys
import subprocess

from pathlib import Path


ROOT = Path(__file__).resolve().parent

episode_name = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "001_bluetooth"
)

EPISODE = ROOT / "episodes" / episode_name
RENDERS = EPISODE / "renders"


# ==========================================
# CONFIGURACION
# ==========================================

video_name = (
    sys.argv[2]
    if len(sys.argv) > 2
    else "episode_ambience_v5.mp4"
)

video = RENDERS / video_name

subtitles = EPISODE / "subtitles.ass"

output = RENDERS / (
    f"{video.stem}_subtitled.mp4"
)


# ==========================================
# VALIDAR ARCHIVOS
# ==========================================

for path in [video, subtitles]:

    if not path.exists():
        raise FileNotFoundError(path)


# ==========================================
# INFORMACION
# ==========================================

print("\n" + "=" * 50)
print("BEYOND THE BYTE - SUBTITLES")
print("=" * 50)

print(f"Episodio: {episode_name}")
print(f"Video: {video.name}")
print(f"Subtitulos: {subtitles.name}")
print("Audio: conservar mezcla original")


# ==========================================
# PROCESAR VIDEO
# ==========================================

command = [
    "ffmpeg",
    "-y",
    "-hide_banner",

    "-i", str(video),

    # Incorporar subtitulos
    "-vf", "ass=subtitles.ass",

    # Seleccionar video y audio originales
    "-map", "0:v:0",
    "-map", "0:a:0",

    # Codificacion de video
    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "18",
    "-pix_fmt", "yuv420p",

    # Conservar audio sin recodificar
    "-c:a", "copy",

    "-movflags", "+faststart",

    str(output)
]


subprocess.run(
    command,
    cwd=str(EPISODE),
    check=True
)


# ==========================================
# RESULTADO
# ==========================================

print("\n" + "=" * 50)
print("SUBTITULOS INCORPORADOS CORRECTAMENTE")
print("=" * 50)

print(f"Archivo: {output}")
