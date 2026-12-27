
import json
import sys
import math
import subprocess
import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parent

parser = argparse.ArgumentParser()

parser.add_argument(
    "episode",
    nargs="?",
    default="001_bluetooth"
)

parser.add_argument(
    "--quality",
    choices=["preview", "full_hd"],
    default="preview"
)

options = parser.parse_args()

episode_name = options.episode

EPISODE = ROOT / "episodes" / episode_name

RENDERS = EPISODE / "renders"

if options.quality == "full_hd":

    RENDERS = RENDERS / "full_hd"

CONFIG = EPISODE / "episode.json"


# ==========================================
# FUNCIONES
# ==========================================

def run(command):

    subprocess.run(
        command,
        check=True
    )


def get_duration(path):

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return float(result.stdout.strip())


# ==========================================
# CARGAR CONFIGURACION
# ==========================================

with open(CONFIG, "r", encoding="utf-8") as file:

    config = json.load(file)


narration = EPISODE / config["narration"]

if options.quality == "full_hd":

    output = RENDERS / "episode_full_hd.mp4"

    width = 1080
    height = 1920

else:

    output = RENDERS / config["output"]

    width = config["width"]
    height = config["height"]

fps = config["fps"]

scenes = config["scenes"]

if not narration.exists():

    raise FileNotFoundError(narration)


audio_duration = get_duration(narration)

print("\n" + "=" * 50)
print(config["title"])
print("=" * 50)

print(f"Narracion: {audio_duration:.3f} segundos")
print(f"Resolucion: {width}x{height}")
print(f"FPS: {fps}")
print(f"Escenas: {len(scenes)}")


# ==========================================
# VALIDAR ARCHIVOS Y TIEMPOS
# ==========================================

if not scenes or scenes[0]["start"] != 0:

    raise ValueError(
        "La primera escena debe comenzar en 0"
    )

for index, scene in enumerate(scenes):

    source = RENDERS / scene["file"]

    if not source.exists():

        raise FileNotFoundError(source)

    if index > 0:

        if scene["start"] <= scenes[index - 1]["start"]:

            raise ValueError(
                "Los tiempos deben ser crecientes"
            )

    if scene["start"] >= audio_duration:

        raise ValueError(
            "Una escena comienza despues del audio"
        )


# ==========================================
# PREPARAR CARPETA TEMPORAL
# ==========================================

TEMP = RENDERS / "assembly_temp"

TEMP.mkdir(
    parents=True,
    exist_ok=True
)

processed_scenes = []


# ==========================================
# AJUSTAR DURACION DE CADA ESCENA
# ==========================================

for index, scene in enumerate(scenes):

    source = RENDERS / scene["file"]

    start = scene["start"]

    if index + 1 < len(scenes):

        end = scenes[index + 1]["start"]

    else:

        end = audio_duration

    # Alinear los cortes con los fotogramas
    start_frame = round(start * fps)

    if index + 1 < len(scenes):

        end_frame = round(end * fps)

    else:

        end_frame = math.ceil(end * fps)

    frame_count = end_frame - start_frame

    target_duration = frame_count / fps

    original_duration = get_duration(source)

    pts_factor = target_duration / original_duration

    speed = original_duration / target_duration

    destination = TEMP / f"scene_{index + 1:02d}.mp4"

    print("\n" + "-" * 50)

    print(
        f"Escena {index + 1}: {source.name}"
    )

    print(
        f"Original: {original_duration:.3f}s"
    )

    print(
        f"Objetivo: {target_duration:.3f}s"
    )

    print(
        f"Velocidad: {speed:.2f}x"
    )

    filters = (
        f"setpts={pts_factor:.10f}*PTS,"
        f"scale={width}:{height},"
        f"setsar=1,"
        f"fps={fps},"
        f"tpad=stop_mode=clone:stop_duration=1,"
        f"trim=end_frame={frame_count},"
        f"setpts=N/({fps}*TB)"
    )

    command = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-i", str(source),
        "-vf", filters,
        "-an",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        str(destination)
    ]

    run(command)

    processed_scenes.append(destination)

    print("Escena procesada correctamente")


# ==========================================
# GENERAR LISTA DE CONCATENACION
# ==========================================

concat_file = TEMP / "concat.txt"

with open(
    concat_file,
    "w",
    encoding="utf-8"
) as file:

    for scene in processed_scenes:

        file.write(
            f"file '{scene.name}'\n"
        )


# ==========================================
# UNIR ESCENAS Y NARRACION
# ==========================================

print("\nEnsamblando episodio completo...")

command = [
    "ffmpeg",
    "-y",
    "-hide_banner",
    "-loglevel", "error",

    "-f", "concat",
    "-safe", "0",
    "-i", str(concat_file),

    "-i", str(narration),

    "-map", "0:v:0",
    "-map", "1:a:0",

    "-c:v", "copy",

    "-c:a", "aac",
    "-b:a", "192k",

    "-shortest",
    "-movflags", "+faststart",

    str(output)
]

run(command)


# ==========================================
# RESULTADO
# ==========================================

final_duration = get_duration(output)

print("\n" + "=" * 50)
print("EPISODIO GENERADO CORRECTAMENTE")
print("=" * 50)

print(f"Archivo: {output}")
print(f"Duracion: {final_duration:.3f}s")
print(f"Resolucion: {width}x{height}")
print(f"FPS: {fps}")
