
import json
import math
import time
import argparse
import subprocess

from pathlib import Path
from fractions import Fraction


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def probe_video(path):

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries",
            (
                "stream=codec_type,width,height,"
                "duration,nb_frames,avg_frame_rate"
            ),
            "-of", "json",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    data = json.loads(result.stdout)

    video_streams = [
        stream
        for stream in data["streams"]
        if stream["codec_type"] == "video"
    ]

    audio_streams = [
        stream
        for stream in data["streams"]
        if stream["codec_type"] == "audio"
    ]

    if not video_streams:

        raise ValueError(
            f"El archivo no contiene video: {path}"
        )

    if not audio_streams:

        raise ValueError(
            f"El archivo no contiene audio: {path}"
        )

    video = video_streams[0]

    duration = float(video["duration"])
    frames = int(video["nb_frames"])

    fps = float(
        Fraction(video["avg_frame_rate"])
    )

    if not math.isfinite(duration) or duration <= 0:

        raise ValueError(
            f"Duracion invalida: {path}"
        )

    if frames <= 0 or fps <= 0:

        raise ValueError(
            f"Fotogramas o FPS invalidos: {path}"
        )

    return {
        "duration": duration,
        "frames": frames,
        "width": int(video["width"]),
        "height": int(video["height"]),
        "fps": fps
    }


# ==========================================
# VALIDAR RESULTADO
# ==========================================

def validate_result(original, final):

    for key in [
        "frames",
        "width",
        "height"
    ]:

        if original[key] != final[key]:

            raise RuntimeError(
                f"El procesamiento modifico {key}: "
                f"{original[key]} -> {final[key]}"
            )

    if abs(
        original["fps"] - final["fps"]
    ) > 0.001:

        raise RuntimeError(
            "El procesamiento modifico los FPS."
        )

    if abs(
        original["duration"] - final["duration"]
    ) > 0.05:

        raise RuntimeError(
            "El procesamiento modifico "
            "la duracion del video."
        )


# ==========================================
# INCORPORAR SUBTITULOS
# ==========================================

def edit_video(
    episode,
    language,
    quality,
    force
):

    started = time.perf_counter()

    episode_dir = EPISODES / episode
    language_dir = episode_dir / language

    output_dir = (
        language_dir / "output" / quality
    )

    video = output_dir / "episode_audio.mp4"

    subtitles = language_dir / "subtitles.ass"

    output = output_dir / "episode_final.mp4"

    temporary_output = (
        output_dir / "episode_final.tmp.mp4"
    )

    # ==========================================
    # VALIDAR ARCHIVOS
    # ==========================================

    dependencies = [
        video,
        subtitles
    ]

    for path in dependencies:

        if not path.is_file():

            raise FileNotFoundError(path)

        if path.stat().st_size == 0:

            raise ValueError(
                f"Archivo vacio: {path}"
            )

    if video.resolve() == output.resolve():

        raise ValueError(
            "El video de entrada y salida "
            "no pueden ser iguales."
        )

    original = probe_video(video)

    # ==========================================
    # COMPROBAR RESULTADO EXISTENTE
    # ==========================================

    if output.is_file() and not force:

        latest_input = max(
            path.stat().st_mtime
            for path in dependencies
        )

        if (
            output.stat().st_mtime >= latest_input
            and output.stat().st_size > 0
        ):

            try:

                current = probe_video(output)

                validate_result(
                    original,
                    current
                )

            except (
                subprocess.CalledProcessError,
                ValueError,
                RuntimeError,
                KeyError,
                IndexError,
                ZeroDivisionError
            ):

                print(
                    "El resultado anterior no es "
                    "valido. Regenerando..."
                )

            else:

                print(
                    f"\nEl video final ya esta "
                    f"actualizado: {output}"
                )

                print(
                    "Usa --force para regenerarlo."
                )

                return

    # ==========================================
    # INFORMACION
    # ==========================================

    print("\n" + "=" * 55)
    print("BEYOND THE BYTE - SUBTITLES")
    print("=" * 55)

    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print(f"Calidad: {quality}")
    print(f"Video: {video.name}")
    print(f"Subtitulos: {subtitles.name}")

    print(
        f'Duracion: {original["duration"]:.3f}s'
    )

    print(
        f'Resolucion: {original["width"]}'
        f'x{original["height"]}'
    )

    print(f'FPS: {original["fps"]:g}')

    print(
        f'Fotogramas: {original["frames"]}'
    )

    print("Audio: conservar mezcla original")

    # ==========================================
    # PROCESAR VIDEO
    # ==========================================

    crf = (
        "16"
        if quality == "full_hd"
        else "18"
    )

    command = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel", "error",

        "-i", str(video),

        "-vf", "ass=subtitles.ass",

        "-map", "0:v:0",
        "-map", "0:a:0",

        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", crf,

        "-pix_fmt", "yuv420p",

        "-c:a", "copy",

        "-movflags", "+faststart",

        str(temporary_output)
    ]

    print("\nIncorporando subtitulos...")

    subprocess.run(
        command,
        cwd=str(language_dir),
        check=True
    )

    # ==========================================
    # VALIDAR RESULTADO FINAL
    # ==========================================

    final = probe_video(
        temporary_output
    )

    validate_result(
        original,
        final
    )

    temporary_output.replace(output)

    elapsed = time.perf_counter() - started

    size_mb = (
        output.stat().st_size / (1024 ** 2)
    )

    # ==========================================
    # RESULTADO
    # ==========================================

    print("\n" + "=" * 55)
    print("VIDEO FINAL GENERADO CORRECTAMENTE")
    print("=" * 55)

    print(f"Idioma: {language}")
    print(f"Calidad: {quality}")
    print(f"Archivo: {output}")

    print(
        f'Duracion: {final["duration"]:.3f}s'
    )

    print(
        f'Resolucion: {final["width"]}'
        f'x{final["height"]}'
    )

    print(f'FPS: {final["fps"]:g}')

    print(
        f'Fotogramas: {final["frames"]}'
    )

    print(f"Tamano: {size_mb:.2f} MB")
    print(f"Tiempo: {elapsed:.2f}s")


# ==========================================
# ARGUMENTOS
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "episode",
        nargs="?",
        default="001_bluetooth"
    )

    parser.add_argument(
        "--language",
        choices=["en", "es", "all"],
        default="en"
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

    args = parser.parse_args()

    languages = (
        ["en", "es"]
        if args.language == "all"
        else [args.language]
    )

    started = time.perf_counter()

    for language in languages:

        edit_video(
            episode=args.episode,
            language=language,
            quality=args.quality,
            force=args.force
        )

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 55)
    print("PROCESO DE EDICION FINALIZADO")
    print("=" * 55)

    print(f"Idiomas procesados: {len(languages)}")
    print(f"Tiempo total: {elapsed:.2f}s")


if __name__ == "__main__":
    main()


