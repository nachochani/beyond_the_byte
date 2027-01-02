
import json
import math
import time
import subprocess
import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def run(command):

    subprocess.run(
        command,
        check=True
    )


def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def get_duration(path):

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    duration = float(result.stdout.strip())

    if not math.isfinite(duration) or duration <= 0:

        raise ValueError(
            f"Duracion invalida: {path}"
        )

    return duration


def get_frame_count(path):

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=nb_frames",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    value = result.stdout.strip()

    if value.isdigit():

        return int(value)

    # Alternativa si el archivo no contiene
    # la cantidad de fotogramas en sus metadatos.
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-count_frames",
            "-show_entries", "stream=nb_read_frames",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return int(result.stdout.strip())


# ==========================================
# VALIDAR ESCENAS
# ==========================================

def validate_scenes(
    scenes,
    renders,
    audio_duration,
    fps
):

    if not scenes or scenes[0]["start"] != 0:

        raise ValueError(
            "La primera escena debe comenzar en 0."
        )

    for index, scene in enumerate(scenes):

        source = renders / scene["file"]

        if not source.is_file():

            raise FileNotFoundError(source)

        start = float(scene["start"])

        if not 0 <= start < audio_duration:

            raise ValueError(
                f"Inicio invalido: {scene['id']}"
            )

        if index > 0:

            previous = scenes[index - 1]["start"]

            if start <= previous:

                raise ValueError(
                    "Los tiempos deben ser crecientes."
                )

        start_frame = round(start * fps)

        if index + 1 < len(scenes):

            end_frame = round(
                scenes[index + 1]["start"] * fps
            )

        else:

            end_frame = math.ceil(
                audio_duration * fps
            )

        if end_frame <= start_frame:

            raise ValueError(
                f"Escena sin fotogramas: {scene['id']}"
            )


# ==========================================
# ENSAMBLAR EPISODIO
# ==========================================

def assemble_episode(
    episode,
    language,
    quality,
    force
):

    started = time.perf_counter()

    episode_dir = EPISODES / episode
    language_dir = episode_dir / language

    renders = episode_dir / "renders"

    if quality == "full_hd":

        renders = renders / "full_hd"

    config_path = episode_dir / "episode.json"

    timeline_path = language_dir / "timeline.json"

    narration = language_dir / "narration.wav"

    output_dir = (
        language_dir / "output" / quality
    )

    output = (
        output_dir / "episode_assembled.mp4"
    )

    temp = output_dir / "assembly_temp"

    for path in [
        config_path,
        timeline_path,
        narration
    ]:

        if not path.is_file():

            raise FileNotFoundError(path)

    config = load_json(config_path)
    timeline = load_json(timeline_path)

    if timeline["language"] != language:

        raise ValueError(
            "El idioma de la timeline no coincide."
        )

    if timeline["episode"] != episode:

        raise ValueError(
            "La timeline pertenece a otro episodio."
        )

    # ==========================================
    # RESOLUCION Y CONFIGURACION
    # ==========================================

    if quality == "full_hd":

        width = 1080
        height = 1920

    else:

        width = config["width"]
        height = config["height"]

    fps = config["fps"]

    if fps <= 0:

        raise ValueError("FPS invalidos.")

    scenes = timeline["scenes"]

    audio_duration = get_duration(narration)

    timeline_duration = float(
        timeline["duration"]
    )

    # Permitir diferencias pequenas de redondeo.
    if abs(
        audio_duration - timeline_duration
    ) > 0.05:

        raise ValueError(
            "La duracion de la timeline no coincide "
            "con la narracion. Regenera los timestamps, "
            "la alineacion y la timeline."
        )

    validate_scenes(
        scenes,
        renders,
        audio_duration,
        fps
    )

    expected_frames = math.ceil(
        audio_duration * fps
    )

    # ==========================================
    # COMPROBAR RESULTADO EXISTENTE
    # ==========================================

    dependencies = [
        config_path,
        timeline_path,
        narration
    ]

    dependencies.extend(
        renders / scene["file"]
        for scene in scenes
    )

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

                current_frames = get_frame_count(
                    output
                )

            except (
                subprocess.CalledProcessError,
                ValueError
            ):

                current_frames = -1

            if current_frames == expected_frames:

                print(
                    f"\nEl episodio ya esta ensamblado: "
                    f"{output}"
                )

                print(
                    "Usa --force para regenerarlo."
                )

                return

    # ==========================================
    # PREPARAR CARPETAS
    # ==========================================

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    temp.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n" + "=" * 55)
    print(config["title"])
    print("=" * 55)

    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print(f"Calidad: {quality}")
    print(f"Narracion: {audio_duration:.3f}s")
    print(f"Resolucion: {width}x{height}")
    print(f"FPS: {fps}")
    print(f"Escenas: {len(scenes)}")
    print(f"Fotogramas esperados: {expected_frames}")

    processed_scenes = []

    # ==========================================
    # AJUSTAR DURACION DE CADA ESCENA
    # ==========================================

    for index, scene in enumerate(scenes):

        source = renders / scene["file"]

        start = scene["start"]

        start_frame = round(start * fps)

        if index + 1 < len(scenes):

            end = scenes[index + 1]["start"]

            end_frame = round(end * fps)

        else:

            end_frame = expected_frames

        frame_count = end_frame - start_frame

        target_duration = frame_count / fps

        original_duration = get_duration(source)

        pts_factor = (
            target_duration / original_duration
        )

        speed = (
            original_duration / target_duration
        )

        destination = (
            temp / f"scene_{index + 1:02d}.mp4"
        )

        print("\n" + "-" * 55)

        print(
            f"Escena {index + 1}/{len(scenes)}: "
            f"{scene['id']}"
        )

        print(f"Archivo: {source.name}")

        print(
            f"Original: {original_duration:.3f}s"
        )

        print(
            f"Objetivo: {target_duration:.3f}s"
        )

        print(f"Velocidad: {speed:.2f}x")
        print(f"Fotogramas: {frame_count}")

        if speed > 1.5 or speed < 0.65:

            print(
                "ADVERTENCIA: cambio de velocidad "
                "considerable. Revisar visualmente."
            )

        filters = (
            f"setpts={pts_factor:.10f}*(PTS-STARTPTS),"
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

        actual_frames = get_frame_count(
            destination
        )

        if actual_frames != frame_count:

            raise RuntimeError(
                f"Fotogramas incorrectos en "
                f"{scene['id']}: "
                f"{actual_frames}/{frame_count}"
            )

        processed_scenes.append(destination)

        print("Escena procesada correctamente.")

    # ==========================================
    # GENERAR LISTA DE CONCATENACION
    # ==========================================

    concat_file = temp / "concat.txt"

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

    temporary_output = (
        output_dir / "episode_assembled.tmp.mp4"
    )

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

        "-movflags", "+faststart",

        str(temporary_output)
    ]

    run(command)

    # ==========================================
    # VALIDAR RESULTADO FINAL
    # ==========================================

    final_frames = get_frame_count(
        temporary_output
    )

    final_duration = get_duration(
        temporary_output
    )

    if final_frames != expected_frames:

        raise RuntimeError(
            f"Fotogramas finales incorrectos: "
            f"{final_frames}/{expected_frames}"
        )

    if abs(
        final_duration - audio_duration
    ) > (1 / fps) + 0.05:

        raise RuntimeError(
            "La duracion final no coincide "
            "con la narracion."
        )

    # Reemplazar el resultado anterior solamente
    # cuando el nuevo archivo haya sido validado.
    temporary_output.replace(output)

    elapsed = time.perf_counter() - started

    # ==========================================
    # RESULTADO
    # ==========================================

    print("\n" + "=" * 55)
    print("EPISODIO ENSAMBLADO CORRECTAMENTE")
    print("=" * 55)

    print(f"Idioma: {language}")
    print(f"Calidad: {quality}")
    print(f"Archivo: {output}")
    print(f"Duracion: {final_duration:.3f}s")
    print(f"Resolucion: {width}x{height}")
    print(f"FPS: {fps}")
    print(f"Fotogramas: {final_frames}")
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

        assemble_episode(
            episode=args.episode,
            language=language,
            quality=args.quality,
            force=args.force
        )

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 55)
    print("PROCESO DE ENSAMBLADO FINALIZADO")
    print("=" * 55)

    print(f"Idiomas procesados: {len(languages)}")
    print(f"Tiempo total: {elapsed:.2f}s")


if __name__ == "__main__":
    main()
