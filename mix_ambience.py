
import json
import math
import time
import subprocess
import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"

AMBIENCE_DIR = ROOT / "assets" / "audio" / "ambience"
SFX_DIR = ROOT / "assets" / "audio" / "sfx"


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def save_json(path, data):

    temp = path.with_suffix(".json.tmp")

    temp.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temp.replace(path)


def probe_video(path):

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries",
            "stream=duration,nb_frames",
            "-of", "json",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    data = json.loads(result.stdout)

    stream = data["streams"][0]

    duration = float(stream["duration"])
    frames = int(stream["nb_frames"])

    if not math.isfinite(duration) or duration <= 0:

        raise ValueError(
            f"Duracion invalida: {path}"
        )

    if frames <= 0:

        raise ValueError(
            f"Cantidad de fotogramas invalida: {path}"
        )

    return duration, frames


# ==========================================
# ALINEAR ESCENAS CON LOS FOTOGRAMAS
# ==========================================

def build_scene_map(
    timeline,
    fps,
    total_frames
):

    scenes = timeline["scenes"]

    if not scenes or scenes[0]["start"] != 0:

        raise ValueError(
            "Timeline invalida."
        )

    scene_map = {}

    for index, scene in enumerate(scenes):

        scene_id = scene["id"]

        if scene_id in scene_map:

            raise ValueError(
                f"Escena duplicada: {scene_id}"
            )

        start_frame = round(
            scene["start"] * fps
        )

        if index + 1 < len(scenes):

            end_frame = round(
                scenes[index + 1]["start"] * fps
            )

        else:

            end_frame = total_frames

        if not 0 <= start_frame < end_frame <= total_frames:

            raise ValueError(
                f"Fotogramas invalidos: {scene_id}"
            )

        scene_map[scene_id] = {
            "start_frame": start_frame,
            "end_frame": end_frame,
            "frame_count": end_frame - start_frame,
            "start": start_frame / fps,
            "end": end_frame / fps
        }

    return scene_map


# ==========================================
# RESOLVER REFERENCIAS TEMPORALES
# ==========================================

def resolve_time(reference, scene_map, fps):

    scene_id = reference["scene"]

    if scene_id not in scene_map:

        raise ValueError(
            f"Escena desconocida: {scene_id}"
        )

    scene = scene_map[scene_id]

    offset = float(
        reference.get("offset", 0)
    )

    if not math.isfinite(offset):

        raise ValueError(
            f"Offset invalido: {scene_id}"
        )

    if "frame" in reference:

        frame = reference["frame"]
        original_frames = reference["frames"]

        if not isinstance(frame, int):

            raise ValueError(
                f"Fotograma invalido: {scene_id}"
            )

        if not isinstance(original_frames, int):

            raise ValueError(
                f"Cantidad de fotogramas invalida: {scene_id}"
            )

        if not 1 <= frame <= original_frames:

            raise ValueError(
                f"Fotograma fuera de rango: {scene_id}"
            )

        progress = (
            (frame - 1) / original_frames
        )

        relative_frame = round(
            progress * scene["frame_count"]
        )

        relative_frame = min(
            relative_frame,
            scene["frame_count"] - 1
        )

        target_frame = (
            scene["start_frame"] + relative_frame
        )

        seconds = target_frame / fps

    else:

        point = reference.get("point", "start")

        if point not in ["start", "end"]:

            raise ValueError(
                f"Punto temporal invalido: {point}"
            )

        seconds = scene[point]

    return seconds + offset


# ==========================================
# MEZCLAR AUDIO
# ==========================================

def mix_ambience(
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

    config_path = episode_dir / "episode.json"
    audio_path = episode_dir / "audio.json"

    timeline_path = language_dir / "timeline.json"

    narration = language_dir / "narration.wav"

    video = output_dir / "episode_assembled.mp4"

    output = output_dir / "episode_audio.mp4"

    report_path = output_dir / "audio_timeline.json"

    # ==========================================
    # VALIDAR ARCHIVOS
    # ==========================================

    dependencies = [
        config_path,
        audio_path,
        timeline_path,
        narration,
        video
    ]

    for path in dependencies:

        if not path.is_file():

            raise FileNotFoundError(path)

    config = load_json(config_path)
    audio_config = load_json(audio_path)
    timeline = load_json(timeline_path)

    if timeline["language"] != language:

        raise ValueError(
            "Idioma de timeline incorrecto."
        )

    if timeline["episode"] != episode:

        raise ValueError(
            "Episodio de timeline incorrecto."
        )

    ambience_config = audio_config.get(
        "ambience", []
    )

    sfx_config = audio_config.get(
        "sfx", []
    )

    for ambience in ambience_config:

        dependencies.append(
            AMBIENCE_DIR / ambience["file"]
        )

    for sfx in sfx_config:

        dependencies.append(
            SFX_DIR / sfx["file"]
        )

    for path in dependencies:

        if not path.is_file():

            raise FileNotFoundError(path)

    fps = config["fps"]

    if not math.isfinite(fps) or fps <= 0:

        raise ValueError("FPS invalidos.")

    duration, total_frames = probe_video(video)

    if abs(
        duration - timeline["duration"]
    ) > (1 / fps) + 0.05:

        raise ValueError(
            "La timeline no coincide con el video."
        )

    # Evitar mezclar una narracion o timeline nueva
    # con un video ensamblado anteriormente.

    if video.stat().st_mtime < max(
        narration.stat().st_mtime,
        timeline_path.stat().st_mtime
    ):

        raise ValueError(
            "El video ensamblado esta desactualizado. "
            "Ejecuta assemble_episode.py nuevamente."
        )

    scene_map = build_scene_map(
        timeline,
        fps,
        total_frames
    )

    # ==========================================
    # COMPROBAR RESULTADO EXISTENTE
    # ==========================================

    if (
        output.is_file()
        and report_path.is_file()
        and not force
    ):

        latest_input = max(
            path.stat().st_mtime
            for path in dependencies
        )

        if (
            output.stat().st_mtime >= latest_input
            and report_path.stat().st_mtime >= latest_input
        ):

            try:

                old_duration, old_frames = probe_video(
                    output
                )

            except (
                subprocess.CalledProcessError,
                ValueError,
                KeyError,
                IndexError
            ):

                old_duration = 0
                old_frames = 0

            if (
                old_frames == total_frames
                and abs(old_duration - duration) < 0.05
            ):

                print(
                    f"\nEl audio ya esta actualizado: "
                    f"{output}"
                )

                print(
                    "Usa --force para regenerarlo."
                )

                return

    # ==========================================
    # ENTRADAS PRINCIPALES
    # ==========================================

    command = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel", "error",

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

    report = {
        "episode": episode,
        "language": language,
        "quality": quality,
        "duration": duration,
        "fps": fps,
        "frames": total_frames,
        "ambience": [],
        "sfx": []
    }

    print("\n" + "=" * 55)
    print("BEYOND THE BYTE - AMBIENCE MIX")
    print("=" * 55)

    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print(f"Calidad: {quality}")
    print(f"Duracion: {duration:.3f}s")

    print("\nAMBIENTES")
    print("-" * 55)

    # ==========================================
    # PROCESAR AMBIENTES
    # ==========================================

    for index, ambience in enumerate(
        ambience_config
    ):

        path = AMBIENCE_DIR / ambience["file"]

        start = resolve_time(
            ambience["start"],
            scene_map,
            fps
        )

        end = resolve_time(
            ambience["end"],
            scene_map,
            fps
        )

        start = max(0, start)
        end = min(end, duration)

        offset = float(
            ambience.get("offset", 0)
        )

        volume = float(
            ambience.get("volume", 0.10)
        )

        if not 0 <= start < end:

            raise ValueError(
                f"Tiempo invalido: {path.name}"
            )

        if (
            not math.isfinite(offset)
            or not math.isfinite(volume)
            or offset < 0
            or volume < 0
        ):

            raise ValueError(
                f"Configuracion invalida: {path.name}"
            )

        clip_duration = end - start

        fade_in = min(
            max(
                float(
                    ambience.get("fade_in", 0.4)
                ),
                0
            ),
            clip_duration / 2
        )

        fade_out = min(
            max(
                float(
                    ambience.get("fade_out", 0.4)
                ),
                0
            ),
            clip_duration / 2
        )

        fade_out_start = (
            clip_duration - fade_out
        )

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
            f"atrim=duration={clip_duration:.6f},"
            f"volume={volume},"
        )

        if fade_in > 0:

            audio_filter += (
                f"afade=t=in:st=0:d={fade_in},"
            )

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

        report["ambience"].append({
            "file": ambience["file"],
            "start": round(start, 3),
            "end": round(end, 3),
            "duration": round(clip_duration, 3),
            "offset": offset,
            "volume": volume,
            "fade_in": fade_in,
            "fade_out": fade_out
        })

        print(
            f"{path.name}"
            f" | {start:.3f}s - {end:.3f}s"
            f" | Ganancia: {volume * 100:.0f}%"
        )

    # ==========================================
    # PROCESAR EFECTOS PUNTUALES
    # ==========================================

    print("\nEFECTOS PUNTUALES")
    print("-" * 55)

    for index, sfx in enumerate(sfx_config):

        path = SFX_DIR / sfx["file"]

        start = resolve_time(
            sfx["start"],
            scene_map,
            fps
        )

        volume = float(
            sfx.get("volume", 0.08)
        )

        if (
            not 0 <= start < duration
            or not math.isfinite(volume)
            or volume < 0
        ):

            raise ValueError(
                f"Configuracion invalida: {path.name}"
            )

        delay_ms = round(start * 1000)

        command.extend([
            "-i", str(path)
        ])

        input_index = (
            2 + len(ambience_config) + index
        )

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

        report["sfx"].append({
            "file": sfx["file"],
            "scene": sfx["start"]["scene"],
            "start": round(start, 3),
            "volume": volume
        })

        print(
            f"{path.name}"
            f" | Inicio: {start:.3f}s"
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

    temporary_output = (
        output_dir / "episode_audio.tmp.mp4"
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

        str(temporary_output)
    ])

    # ==========================================
    # EJECUTAR
    # ==========================================

    print("\nMezclando audio...")

    subprocess.run(
        command,
        cwd=str(episode_dir),
        check=True
    )

    # ==========================================
    # VALIDAR RESULTADO
    # ==========================================

    final_duration, final_frames = probe_video(
        temporary_output
    )

    if final_frames != total_frames:

        raise RuntimeError(
            "La mezcla modifico la cantidad "
            "de fotogramas."
        )

    if abs(final_duration - duration) > 0.05:

        raise RuntimeError(
            "La mezcla modifico la duracion del video."
        )

    temporary_output.replace(output)

    save_json(report_path, report)

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 55)
    print("AMBIENTACION COMPLETADA")
    print("=" * 55)

    print(f"Idioma: {language}")
    print(f"Calidad: {quality}")
    print(f"Ambientes: {len(ambience_config)}")
    print(f"Efectos: {len(sfx_config)}")
    print(f"Duracion: {final_duration:.3f}s")
    print(f"Fotogramas: {final_frames}")
    print(f"Tiempo: {elapsed:.2f}s")
    print(f"Archivo: {output}")
    print(f"Reporte: {report_path}")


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

        mix_ambience(
            episode=args.episode,
            language=language,
            quality=args.quality,
            force=args.force
        )

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 55)
    print("PROCESO DE AUDIO FINALIZADO")
    print("=" * 55)

    print(f"Idiomas procesados: {len(languages)}")
    print(f"Tiempo total: {elapsed:.2f}s")


if __name__ == "__main__":
    main()

