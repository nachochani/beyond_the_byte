
import sys
import json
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

AMBIENCE_DIR = ROOT / "assets" / "audio" / "ambience"
SFX_DIR = ROOT / "assets" / "audio" / "sfx"


# ==========================================
# CARGAR CONFIGURACION
# ==========================================

with open(EPISODE / "episode.json", encoding="utf-8") as f:
    config = json.load(f)

ambience_config = config["audio"]["ambience"]

narration = EPISODE / config["narration"]

if options.quality == "full_hd":

    video = RENDERS / "episode_full_hd.mp4"

    output = RENDERS / "episode_full_hd_audio.mp4"

else:

    video = RENDERS / config["output"]

    output = RENDERS / "episode_ambience_v5.mp4"


# ==========================================
# OBTENER DURACION
# ==========================================

def get_duration(path):

    result = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])

    return float(result.decode().strip())


# ==========================================
# VALIDAR ARCHIVOS
# ==========================================

for path in [video, narration]:

    if not path.exists():
        raise FileNotFoundError(path)

duration = get_duration(video)


# ==========================================
# ENTRADAS PRINCIPALES
# ==========================================

command = [
    "ffmpeg",
    "-y",
    "-hide_banner",

    "-i", str(video),
    "-i", str(narration)
]

filters = [
    (
        "[1:a]"
        "aresample=48000,"
        "aformat=channel_layouts=stereo,"
        "asetpts=N/SR/TB,"
        "volume=1.0,"
        "apad,"
        f"atrim=duration={duration}[voice]"
    )
]

mix_inputs = ["[voice]"]


# ==========================================
# PROCESAR AMBIENTES
# ==========================================

print("\n" + "=" * 50)
print("BEYOND THE BYTE - AMBIENCE MIX")
print("=" * 50)

for index, ambience in enumerate(ambience_config):

    path = AMBIENCE_DIR / ambience["file"]

    if not path.exists():
        raise FileNotFoundError(path)

    start = float(ambience["start"])
    end = min(float(ambience["end"]), duration)

    offset = float(ambience.get("offset", 0))
    volume = float(ambience.get("volume", 0.10))

    if not 0 <= start < end:
        raise ValueError(f"Tiempo invalido: {path.name}")

    if offset < 0 or volume < 0:
        raise ValueError(f"Configuracion invalida: {path.name}")

    clip_duration = end - start

    fade_in = min(
        max(float(ambience.get("fade_in", 0.4)), 0),
        clip_duration / 2
    )

    fade_out = min(
        max(float(ambience.get("fade_out", 0.4)), 0),
        clip_duration / 2
    )

    fade_out_start = clip_duration - fade_out

    delay_ms = round(start * 1000)

    command.extend([
        "-stream_loop", "-1",
        "-ss", str(offset),
        "-i", str(path)
    ])

    input_index = index + 2
    label = f"ambience{index}"

    audio_filter = (
        f"[{input_index}:a]"
        "aresample=48000,"
        "aformat=channel_layouts=stereo,"
        "asetpts=N/SR/TB,"
        f"atrim=duration={clip_duration},"
        f"volume={volume},"
    )

    if fade_in > 0:
        audio_filter += f"afade=t=in:st=0:d={fade_in},"

    if fade_out > 0:
        audio_filter += (
            f"afade=t=out:st={fade_out_start}:"
            f"d={fade_out},"
        )

    audio_filter += (
        f"adelay={delay_ms}:all=1"
        f"[{label}]"
    )

    filters.append(audio_filter)
    mix_inputs.append(f"[{label}]")

    print(
        f"{path.name}"
        f" | {start:.2f}s - {end:.2f}s"
        f" | Ganancia: {volume * 100:.0f}%"
    )

# ==========================================
# PROCESAR EFECTOS PUNTUALES
# ==========================================

sfx_config = config["audio"].get("sfx", [])

print("\nEFECTOS PUNTUALES")
print("-" * 50)

for index, sfx in enumerate(sfx_config):

    path = SFX_DIR / sfx["file"]

    if not path.exists():
        raise FileNotFoundError(path)

    start = float(sfx["start"])
    volume = float(sfx.get("volume", 0.08))

    if not 0 <= start < duration or volume < 0:
        raise ValueError(f"Configuracion invalida: {path.name}")

    delay_ms = round(start * 1000)

    command.extend([
        "-i", str(path)
    ])

    input_index = 2 + len(ambience_config) + index
    label = f"sfx{index}"

    audio_filter = (
        f"[{input_index}:a]"
        "aresample=48000,"
        "aformat=channel_layouts=stereo,"
        "asetpts=N/SR/TB,"
        f"volume={volume},"
        f"adelay={delay_ms}:all=1,"
        f"atrim=duration={duration}"
        f"[{label}]"
    )

    filters.append(audio_filter)
    mix_inputs.append(f"[{label}]")

    print(
        f"{path.name}"
        f" | Inicio: {start:.2f}s"
        f" | Ganancia: {volume * 100:.0f}%"
    )


# ==========================================
# MEZCLA FINAL
# ==========================================

filters.append(
    "".join(mix_inputs) +
    f"amix=inputs={len(mix_inputs)}:"
    "duration=first:"
    "normalize=0,"
    "alimiter=limit=0.95:level=0:latency=1[aout]"
)

command.extend([
    "-filter_complex", ";".join(filters),

    "-map", "0:v:0",
    "-map", "[aout]",

    "-c:v", "copy",

    "-c:a", "aac",
    "-b:a", "192k",
    "-ar", "48000",

    "-movflags", "+faststart",

    str(output)
])


# ==========================================
# EJECUTAR
# ==========================================

subprocess.run(
    command,
    cwd=str(EPISODE),
    check=True
)

print("\n" + "=" * 50)
print("AMBIENTACION COMPLETADA")
print("=" * 50)

print(f"Archivo: {output}")
