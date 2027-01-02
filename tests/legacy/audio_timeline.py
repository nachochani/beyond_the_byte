
import sys
import json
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

MUSIC_DIR = ROOT / "assets" / "audio" / "music"
SFX_DIR = ROOT / "assets" / "audio" / "sfx"


# ==========================================
# CARGAR CONFIGURACION
# ==========================================

with open(EPISODE / "episode.json", encoding="utf-8") as f:
    config = json.load(f)

music_config = config["audio"]["music"]

sfx_config = config["audio"].get("sfx", [])

music_name = (
    sys.argv[2]
    if len(sys.argv) > 2
    else music_config["file"]
)

music_volume = float(music_config["volume"])
music_start = float(music_config.get("start", 0))
fade_in = float(music_config["fade_in"])
fade_out = float(music_config["fade_out"])


# ==========================================
# ARCHIVOS
# ==========================================

video = RENDERS / config["output"]

narration = EPISODE / "narration.wav"

music = MUSIC_DIR / music_name

output = RENDERS / (
    f"episode_{music.stem}_sync_test.mp4"
)

sfx_files = [
    SFX_DIR / effect["file"]
    for effect in sfx_config
]


# ==========================================
# VALIDAR ARCHIVOS
# ==========================================

for path in [
    video,
    narration,
    music,
    *sfx_files
]:

    if not path.exists():

        raise FileNotFoundError(path)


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


duration = get_duration(video)

# Fotogramas de Blender numerados desde 1. Los cortes siguen assemble_episode.py.
def sync_effects():
    scenes = config["scenes"]
    fps = config["fps"]
    cuts = [round(scene["start"] * fps) for scene in scenes]
    cuts.append(round(duration * fps))
    cues = {
        "bluetooth_intro_v8": (180, [("digital_pulse", 60, 0)]),
        "harald_animated_v2": (180, [("soft_impact", 50, 0)]),
        "scandinavia_v7": (180, [("nordic_wind", 1, 0)]),
        "bluetooth_origin_v3": (270, [("retro_startup", 90, -0.10)]),
        "connected_devices_v5": (300, [
            ("digital_connection", frame, 0) for frame in (80, 110, 140)
        ]),
        "bluetooth_runes_v2": (240, [
            ("energy_buildup", 160, -1.65), ("energy_impact", 160, 0)
        ]),
        "bluetooth_ending_v2": (210, [("connection_chime", 85, 0)])
    }
    events = []
    for i, scene in enumerate(scenes):
        count, markers = cues[Path(scene["file"]).stem]
        for name, frame, offset in markers:
            visual = cuts[i] + round((frame - 1) * (cuts[i+1] - cuts[i]) / count)
            events.append((name + ".wav", round(visual / fps + offset, 3)))
    if [e["file"] for e in sfx_config] != [name for name, _ in events]:
        raise ValueError("Revisar el orden de los efectos en episode.json")
    for effect, (_, seconds) in zip(sfx_config, events):
        effect["start"] = seconds

sync_effects()

fade_out_start = max(
    0,
    duration - fade_out
)


# ==========================================
# ENTRADAS DE FFMPEG
# ==========================================

command = [
    "ffmpeg",
    "-y",
    "-hide_banner",

    # Entrada 0: Video
    "-i", str(video),

    # Entrada 1: Narracion
    "-i", str(narration),

    # Entrada 2: Musica
    "-stream_loop", "-1",
    "-ss", str(music_start),
    "-i", str(music)
]


# Agregar efectos como nuevas entradas

for path in sfx_files:

    command.extend([
        "-i", str(path)
    ])


# ==========================================
# FILTROS DE NARRACION Y MUSICA
# ==========================================

filters = [

    # Narracion
    (
        "[1:a]"
        "aresample=48000,"
        "aformat=channel_layouts=stereo,"
        "asetpts=N/SR/TB,"
        "volume=1.0,"
        "apad,"
        f"atrim=duration={duration}[voice]"
    ),

    # Musica
    (
        "[2:a]"
        "aresample=48000,"
        "aformat=channel_layouts=stereo,"
        "asetpts=N/SR/TB,"
        f"atrim=duration={duration},"
        f"volume={music_volume},"
        f"afade=t=in:st=0:d={fade_in},"
        f"afade=t=out:st={fade_out_start}:"
        f"d={fade_out}[music]"
    )
]

mix_inputs = [
    "[voice]",
    "[music]"
]


# ==========================================
# PROCESAR EFECTOS DE SONIDO
# ==========================================

for index, effect in enumerate(sfx_config):

    input_index = index + 3

    start = float(effect["start"])

    volume = float(effect["volume"])

    if start < 0 or start >= duration:

        raise ValueError(
            f"Tiempo invalido: {effect['file']}"
        )

    if volume < 0:

        raise ValueError(
            f"Volumen invalido: {effect['file']}"
        )

    delay_ms = round(start * 1000)

    label = f"sfx{index}"

    filters.append(
        f"[{input_index}:a]"
        "aresample=48000,"
        "aformat=channel_layouts=stereo,"
        "asetpts=N/SR/TB,"
        f"volume={volume},"
        f"adelay={delay_ms}:all=1"
        f"[{label}]"
    )

    mix_inputs.append(
        f"[{label}]"
    )


# ==========================================
# MEZCLA FINAL
# ==========================================

filters.append(
    "".join(mix_inputs) +
    f"amix=inputs={len(mix_inputs)}:"
    "duration=first:"
    "normalize=0,alimiter=limit=0.94:level=0:latency=1[aout]"
)

filter_complex = ";".join(filters)


# ==========================================
# CONFIGURACION DE SALIDA
# ==========================================

command.extend([

    "-filter_complex", filter_complex,

    "-map", "0:v:0",
    "-map", "[aout]",

    # Conservar imagen original
    "-c:v", "copy",

    # Procesar solamente audio
    "-c:a", "aac",
    "-b:a", "192k",
    "-ar", "48000",

    "-movflags", "+faststart",

    str(output)
])


# ==========================================
# INFORMACION
# ==========================================

print("\n" + "=" * 50)
print("BEYOND THE BYTE - SOUND DESIGN")
print("=" * 50)

print(f"Episodio: {episode_name}")
print(f"Musica: {music_name}")
print(f"Volumen musical: {music_volume * 100:.0f}%")
print(f"Duracion: {duration:.2f}s")

print(f"\nEfectos de sonido: {len(sfx_config)}")

for effect in sfx_config:

    print(
        f" - {effect['file']}"
        f" | Inicio: {effect['start']}s"
        f" | Volumen: {effect['volume'] * 100:.0f}%"
    )


# ==========================================
# EJECUTAR FFMPEG
# ==========================================

subprocess.run(
    command,
    cwd=str(EPISODE),
    check=True
)


# ==========================================
# RESULTADO
# ==========================================

print("\n" + "=" * 50)
print("DISENO SONORO COMPLETADO")
print("=" * 50)

print(f"Archivo: {output}")

