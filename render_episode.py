
import argparse
import json
import subprocess
import sys
import time

from pathlib import Path


ROOT = Path(__file__).resolve().parent

BLENDER = Path(
    r"C:\Program Files\Blender Foundation"
    r"\Blender 5.3\blender.exe"
)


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
    "--quality",
    choices=["preview", "full_hd"],
    default="preview"
)

parser.add_argument(
    "--force",
    action="store_true"
)

options = parser.parse_args()


# ==========================================
# CONFIGURACION
# ==========================================

EPISODE = ROOT / "episodes" / options.episode
CONFIG = EPISODE / "episode.json"

RENDERS = EPISODE / "renders"

OUTPUT = (
    RENDERS / "full_hd"
    if options.quality == "full_hd"
    else RENDERS
)

RENDER_SCRIPT = ROOT / "animations" / "render_animation.py"

VIDEO_SCRIPT = ROOT / "assemble_video.py"

ASSEMBLY_SCRIPT = ROOT / "assemble_episode.py"

AUDIO_SCRIPT = ROOT / "mix_ambience.py"

SUBTITLES_SCRIPT = ROOT / "generate_subtitles.py"

EDIT_SCRIPT = ROOT / "edit_video.py"


# ==========================================
# FUNCIONES
# ==========================================

def run(command):

    subprocess.run(
        [str(arg) for arg in command],
        cwd=ROOT,
        check=True
    )


def format_time(seconds):

    seconds = int(seconds)

    hours, remainder = divmod(seconds, 3600)

    minutes, seconds = divmod(remainder, 60)

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def video_is_current(scene_name):

    video = OUTPUT / f"{scene_name}.mp4"

    frames = OUTPUT / f"{scene_name}_frames"

    images = sorted(frames.glob("frame_*.png"))

    if not video.exists() or not images:
        return False

    if video.stat().st_size == 0:
        return False

    # Comprobar si los fotogramas fueron modificados
    # despues de generar el video.

    latest_frame = max(
        image.stat().st_mtime
        for image in images
    )

    if video.stat().st_mtime < latest_frame:
        return False

    # Verificar resolucion y cantidad de fotogramas.

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries",
            "stream=width,height,nb_frames",
            "-of", "json",
            str(video)
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return False

    try:

        data = json.loads(result.stdout)

        stream = data["streams"][0]

        expected_width, expected_height = (
            (1080, 1920)
            if options.quality == "full_hd"
            else (540, 960)
        )

        return (
            stream["width"] == expected_width
            and stream["height"] == expected_height
            and int(stream["nb_frames"]) == len(images)
        )

    except (ValueError, KeyError, IndexError, TypeError):

        return False


# ==========================================
# VALIDACIONES
# ==========================================

for path in [
    BLENDER,
    CONFIG,
    RENDER_SCRIPT,
    VIDEO_SCRIPT,
    ASSEMBLY_SCRIPT
]:

    if not path.exists():
        raise FileNotFoundError(path)


with open(CONFIG, "r", encoding="utf-8") as file:

    config = json.load(file)


scenes = config["scenes"]

if not scenes:
    raise ValueError("El episodio no contiene escenas")


# Validar todos los archivos .blend antes
# de comenzar el renderizado.

for scene in scenes:

    scene_name = Path(scene["file"]).stem

    blend = RENDERS / f"{scene_name}.blend"

    if not blend.exists():
        raise FileNotFoundError(blend)


OUTPUT.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# INFORMACION GENERAL
# ==========================================

total_scenes = len(scenes)

episode_start = time.perf_counter()

scene_times = []


print("\n" + "=" * 60)
print("BEYOND THE BYTE - PRODUCTION PIPELINE")
print("=" * 60)

print(f"Episodio: {options.episode}")
print(f"Titulo: {config['title']}")
print(f"Calidad: {options.quality}")
print(f"Escenas: {total_scenes}")
print(f"Salida: {OUTPUT}", flush=True)


# ==========================================
# RENDERIZAR ESCENAS
# ==========================================

for index, scene in enumerate(scenes, start=1):

    scene_name = Path(scene["file"]).stem

    scene_start = time.perf_counter()

    print("\n" + "=" * 60)

    print(
        f"ESCENA {index}/{total_scenes}: {scene_name}"
    )

    print("=" * 60, flush=True)


    # ======================================
    # RENDERIZAR FOTOGRAMAS
    # ======================================

    render_command = [
        BLENDER,
        "-b",
        "-t", "0",
        "--python-exit-code", "1",
        "--python", RENDER_SCRIPT,
        "--",
        scene_name,
        "--episode", options.episode,
        "--quality", options.quality
    ]

    if options.force:
        render_command.append("--force")

    run(render_command)


    # ======================================
    # ENSAMBLAR VIDEO
    # ======================================

    if not options.force and video_is_current(scene_name):

        print(
            "Video existente y actualizado. Omitiendo.",
            flush=True
        )

    else:

        run([
            sys.executable,
            VIDEO_SCRIPT,
            scene_name,
            "--episode", options.episode,
            "--quality", options.quality
        ])


    # ======================================
    # PROGRESO
    # ======================================

    elapsed = time.perf_counter() - scene_start

    scene_times.append((scene_name, elapsed))

    total_elapsed = time.perf_counter() - episode_start

    progress = index / total_scenes * 100

    print("\n" + "-" * 60)

    print(f"Escena completada: {scene_name}")

    print(f"Tiempo de escena: {format_time(elapsed)}")

    print(f"Tiempo acumulado: {format_time(total_elapsed)}")

    print(f"Progreso por escenas: {progress:.1f}%")

    print("-" * 60, flush=True)


# ==========================================
# ENSAMBLAR EPISODIO COMPLETO
# ==========================================

print("\n" + "=" * 60)
print("ENSAMBLANDO EPISODIO COMPLETO")
print("=" * 60, flush=True)

run([
    sys.executable,
    ASSEMBLY_SCRIPT,
    options.episode,
    "--quality", options.quality
])


# ==========================================
# POSTPRODUCCION
# ==========================================

print("\n" + "=" * 60)
print("INICIANDO POSTPRODUCCION")
print("=" * 60, flush=True)


# Mezclar narracion, ambientes y efectos

run([
    sys.executable,
    AUDIO_SCRIPT,
    options.episode,
    "--quality", options.quality
])


# Generar subtitulos desde los timestamps

run([
    sys.executable,
    SUBTITLES_SCRIPT,
    options.episode
])


# Incorporar subtitulos al video

run([
    sys.executable,
    EDIT_SCRIPT,
    options.episode,
    "--quality", options.quality
])


final_video = OUTPUT / (
    "episode_final.mp4"
    if options.quality == "full_hd"
    else "episode_ambience_v5_subtitled.mp4"
)

if not final_video.exists():

    raise FileNotFoundError(final_video)

print("\nPOSTPRODUCCION FINALIZADA")

print(f"Video final: {final_video}")



# ==========================================
# RESUMEN FINAL
# ==========================================

total_elapsed = time.perf_counter() - episode_start

print("\n" + "=" * 60)
print("PRODUCCION DEL EPISODIO FINALIZADA")
print("=" * 60)

for name, elapsed in scene_times:

    print(f"{name}: {format_time(elapsed)}")

print("-" * 60)

print(f"Tiempo total: {format_time(total_elapsed)}")

print(f"Escenas completadas: {total_scenes}/{total_scenes}")

print(f"Carpeta de salida: {OUTPUT}")

print("=" * 60)
