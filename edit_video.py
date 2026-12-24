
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


# ==========================================
# CARGAR CONFIGURACION
# ==========================================

with open(EPISODE / "episode.json", encoding="utf-8") as f:
    config = json.load(f)

music_config = config["audio"]["music"]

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

video = RENDERS / "episode_preview.mp4"

narration = EPISODE / "narration.wav"

subtitles = EPISODE / "subtitles.ass"

music = MUSIC_DIR / music_name

output = RENDERS / (
    f"episode_{music.stem}.mp4"
)


# ==========================================
# VALIDAR ARCHIVOS
# ==========================================

for path in [video, narration, subtitles, music]:

    if not path.exists():

        raise FileNotFoundError(path)


# ==========================================
# OBTENER DURACION DEL VIDEO
# ==========================================

def get_duration(path):

    result = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])

    return float(result.decode().strip())


duration = get_duration(video)

fade_out_start = max(
    0,
    duration - fade_out
)


# ==========================================
# FILTROS DE VIDEO Y AUDIO
# ==========================================

filters = (

    # Subtitulos
    "[0:v]ass=subtitles.ass[vout];"

    # Narracion original
    "[1:a]"
    "aresample=48000,"
    "aformat=channel_layouts=stereo,"
    "asetpts=N/SR/TB,"
    "volume=1.0,"
    "apad,"
    f"atrim=duration={duration}[voice];"

    # Musica ambiental
    "[2:a]"
    "aresample=48000,"
    "aformat=channel_layouts=stereo,"
    "asetpts=N/SR/TB,"
    f"atrim=duration={duration},"
    f"volume={music_volume},"
    f"afade=t=in:st=0:d={fade_in},"
    f"afade=t=out:st={fade_out_start}:"
    f"d={fade_out}[music];"

    # Mezclar narracion y musica
    "[voice][music]"
    "amix=inputs=2:"
    "duration=first:"
    "normalize=0[aout]"
)


# ==========================================
# PROCESAR VIDEO
# ==========================================

print("\n" + "=" * 50)
print("BEYOND THE BYTE - POSTPRODUCCION")
print("=" * 50)

print(f"Episodio: {episode_name}")
print(f"Narracion: {narration.name}")
print(f"Musica: {music_name}")
print(f"Volumen: {music_volume * 100:.0f}%")
print(f"Inicio musical: {music_start}s")
print(f"Duracion: {duration:.2f}s")


command = [
    "ffmpeg",
    "-y",
    "-hide_banner",

    # Entrada 0: Video
    "-i", str(video),

    # Entrada 1: Narracion original
    "-i", str(narration),

    # Entrada 2: Musica ambiental
    "-stream_loop", "-1",
    "-ss", str(music_start),
    "-i", str(music),

    "-filter_complex", filters,

    "-map", "[vout]",
    "-map", "[aout]",

    "-t", str(duration),

    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "18",

    "-pix_fmt", "yuv420p",

    "-c:a", "aac",
    "-b:a", "192k",
    "-ar", "48000",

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
print("EDICION COMPLETADA CORRECTAMENTE")
print("=" * 50)

print(f"Archivo: {output}")

