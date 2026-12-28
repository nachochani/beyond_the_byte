
import argparse
import subprocess

from pathlib import Path


ROOT = Path(__file__).resolve().parent


# ==========================================
# ARGUMENTOS
# ==========================================

parser = argparse.ArgumentParser()

parser.add_argument(
    "episode",
    nargs="?",
    default="001_bluetooth"
)

parser.add_argument(
    "video_name",
    nargs="?",
    default=None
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

episode_name = options.episode

EPISODE = ROOT / "episodes" / episode_name

RENDERS = EPISODE / "renders"

if options.quality == "full_hd":

    RENDERS = RENDERS / "full_hd"

    default_video = "episode_full_hd_audio.mp4"

else:

    default_video = "episode_ambience_v5.mp4"


video_name = options.video_name or default_video

video = RENDERS / video_name

subtitles = EPISODE / "subtitles.ass"


if options.quality == "full_hd":

    output = RENDERS / "episode_final.mp4"

else:

    output = RENDERS / (
        f"{video.stem}_subtitled.mp4"
    )


# ==========================================
# VALIDAR ARCHIVOS
# ==========================================

for path in [video, subtitles]:

    if not path.exists():
        raise FileNotFoundError(path)

if video.resolve() == output.resolve():

    raise ValueError(
        "El video de entrada y salida no pueden ser iguales"
    )


# ==========================================
# INFORMACION
# ==========================================

print("\n" + "=" * 50)
print("BEYOND THE BYTE - SUBTITLES")
print("=" * 50)

print(f"Episodio: {episode_name}")
print(f"Calidad: {options.quality}")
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

    "-vf", "ass=subtitles.ass",

    "-map", "0:v:0",
    "-map", "0:a:0",

    "-c:v", "libx264",
    "-preset", "medium",

    "-crf", "16" if options.quality == "full_hd" else "18",

    "-pix_fmt", "yuv420p",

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

