
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time

from pathlib import Path


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"

BLENDER = Path(
    r"C:\Program Files\Blender Foundation"
    r"\Blender 5.3\blender.exe"
)

SCRIPTS = {
    "voice": ROOT / "generate_voice.py",
    "timestamps": ROOT / "generate_timestamps.py",
    "alignment": ROOT / "align_script.py",
    "refinement": ROOT / "refine_timestamps.py",
    "subtitles": ROOT / "generate_subtitles.py",
    "timeline": ROOT / "generate_timeline.py",
    "render": ROOT / "animations" / "render_animation.py",
    "video": ROOT / "assemble_video.py",
    "assembly": ROOT / "assemble_episode.py",
    "audio": ROOT / "mix_ambience.py",
    "edit": ROOT / "edit_video.py"
}


# ==========================================
# FUNCIONES GENERALES
# ==========================================

def run(command):

    subprocess.run(
        [str(arg) for arg in command],
        cwd=ROOT,
        check=True
    )


def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def save_json(path, data):

    temporary = path.with_suffix(".json.tmp")

    temporary.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temporary.replace(path)


def file_hash(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def format_time(seconds):

    seconds = int(seconds)

    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def section(title):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60, flush=True)


def is_current(outputs, dependencies):

    for path in outputs:

        if not path.is_file():
            return False

        if path.stat().st_size == 0:
            return False

    for path in dependencies:

        if not path.is_file():
            raise FileNotFoundError(path)

    latest_input = max(
        path.stat().st_mtime_ns
        for path in dependencies
    )

    return all(
        path.stat().st_mtime_ns >= latest_input
        for path in outputs
    )


# ==========================================
# EJECUTAR MODULOS DE PYTHON
# ==========================================

def run_stage(
    name,
    options,
    language,
    extra_args=None,
    force=False
):

    command = [
        sys.executable,
        SCRIPTS[name],
        options.episode,
        "--language", language
    ]

    if extra_args:

        command.extend(extra_args)

    if force:

        command.append("--force")

    run(command)


def cached_stage(
    name,
    options,
    language,
    outputs,
    dependencies,
    extra_args=None,
    force=False
):

    dependencies = [
        *dependencies,
        SCRIPTS[name]
    ]

    section(
        f"{name.upper()} - {language.upper()}"
    )

    if (
        not force
        and is_current(outputs, dependencies)
    ):

        print(
            "Archivos actualizados. Omitiendo.",
            flush=True
        )

        return

    run_stage(
        name,
        options,
        language,
        extra_args=extra_args,
        force=True
    )

    for path in outputs:

        if (
            not path.is_file()
            or path.stat().st_size == 0
        ):

            raise RuntimeError(
                f"No se genero correctamente: {path}"
            )


# ==========================================
# CONFIGURACION DE NARRACION
# ==========================================

def voice_configuration(options, language_dir, language):

    script = language_dir / "script.txt"

    engine_script = (
        ROOT / "voice_engines"
        / f"{options.engine}_engine.py"
    )

    configuration = {
        "language": language,
        "voice": options.voice,
        "engine": options.engine,
        "script_hash": file_hash(script),
        "engine_hash": file_hash(engine_script),
        "generator_hash": file_hash(SCRIPTS["voice"])
    }

    if options.engine == "qwen":

        reference = (
            ROOT / "assets" / "voices"
            / language / options.voice
            / "reference.wav"
        )

        configuration["reference_hash"] = (
            file_hash(reference)
        )

    return configuration


# ==========================================
# GENERAR O REUTILIZAR NARRACION
# ==========================================

def prepare_voice(options, language_dir, language):

    section(
        f"NARRACION - {language.upper()}"
    )

    script = language_dir / "script.txt"
    narration = language_dir / "narration.wav"

    metadata_path = (
        language_dir / "voice_metadata.json"
    )

    configuration = voice_configuration(
        options,
        language_dir,
        language
    )

    narration_exists = (
        narration.is_file()
        and narration.stat().st_size > 44
    )

    previous_metadata = {}

    if metadata_path.is_file():

        try:

            previous_metadata = load_json(
                metadata_path
            )

        except (ValueError, OSError):

            previous_metadata = {}

    current = (
        narration_exists
        and previous_metadata.get("configuration")
        == configuration
        and previous_metadata.get("narration_hash")
        == file_hash(narration)
    )

    if current and not options.force:

        print(
            "Narracion actualizada. Omitiendo.",
            flush=True
        )

        return

    # Adoptar explicitamente una narracion existente.
    # No se puede verificar su configuracion original.

    if options.reuse_voice:

        if not narration_exists:

            raise FileNotFoundError(narration)

        if narration.stat().st_mtime_ns < script.stat().st_mtime_ns:

            raise RuntimeError(
                "La narracion es anterior al guion. "
                "No se puede reutilizar de forma segura."
            )

        if previous_metadata:

            if not current:

                raise RuntimeError(
                    "La configuracion registrada no coincide. "
                    "Ejecutar sin --reuse-voice."
                )

        print(
            "Reutilizando narracion existente "
            "por solicitud explicita.",
            flush=True
        )

        save_json(
            metadata_path,
            {
                "configuration": configuration,
                "narration_hash": file_hash(narration),
                "origin": "adopted_existing"
            }
        )

        return

    run_stage(
        "voice",
        options,
        language,
        extra_args=[
            "--voice", options.voice,
            "--engine", options.engine
        ],
        force=True
    )

    if (
        not narration.is_file()
        or narration.stat().st_size <= 44
    ):

        raise RuntimeError(
            f"Narracion invalida: {narration}"
        )

    save_json(
        metadata_path,
        {
            "configuration": configuration,
            "narration_hash": file_hash(narration),
            "origin": "generated"
        }
    )


# ==========================================
# PREPARAR IDIOMA
# ==========================================

def prepare_language(options, episode_dir, language):

    language_dir = episode_dir / language

    script = language_dir / "script.txt"
    narration = language_dir / "narration.wav"

    timestamps = language_dir / "timestamps.json"

    aligned = (
        language_dir / "aligned_timestamps.json"
    )

    alignment_report = (
        language_dir / "alignment_report.json"
    )

    refined = (
        language_dir / "refined_timestamps.json"
    )

    refinement_report = (
        language_dir / "refinement_report.json"
    )

    subtitles = language_dir / "subtitles.ass"

    timeline = language_dir / "timeline.json"

    storyboard = episode_dir / "storyboard.json"

    prepare_voice(
        options,
        language_dir,
        language
    )

    # ======================================
    # TIMESTAMPS
    # ======================================

    cached_stage(
        "timestamps",
        options,
        language,
        outputs=[timestamps],
        dependencies=[narration, script],
        force=options.force
    )

    # ======================================
    # ALINEACION
    # ======================================

    cached_stage(
        "alignment",
        options,
        language,
        outputs=[
            aligned,
            alignment_report
        ],
        dependencies=[
            script,
            timestamps
        ],
        force=options.force
    )

    # ======================================
    # REFINAMIENTO ACUSTICO
    # ======================================

    cached_stage(
        "refinement",
        options,
        language,
        outputs=[
            refined,
            refinement_report
        ],
        dependencies=[
            narration,
            aligned
        ],
        force=options.force
    )

    # ======================================
    # SUBTITULOS
    # ======================================

    subtitle_dependencies = [refined]

    for filename in [
        "word_corrections.json",
        "timestamp_overrides.json"
    ]:

        optional_file = language_dir / filename

        if optional_file.is_file():

            subtitle_dependencies.append(
                optional_file
            )

    cached_stage(
        "subtitles",
        options,
        language,
        outputs=[subtitles],
        dependencies=subtitle_dependencies,
        force=options.force
    )

    # ======================================
    # TIMELINE
    # ======================================

    # Mantener los timestamps alineados para
    # sincronizar las escenas, tal como validamos.

    cached_stage(
        "timeline",
        options,
        language,
        outputs=[timeline],
        dependencies=[
            storyboard,
            aligned
        ],
        force=options.force
    )


# ==========================================
# VALIDAR VIDEO RENDERIZADO
# ==========================================

def video_is_current(
    scene_name,
    renders,
    output,
    quality,
    fps
):

    video = output / f"{scene_name}.mp4"

    frames = output / f"{scene_name}_frames"

    blend = renders / f"{scene_name}.blend"

    images = sorted(
        frames.glob("frame_*.png")
    )

    if not images:

        return False

    if not is_current(
        [video],
        [
            blend,
            SCRIPTS["render"],
            SCRIPTS["video"],
            *images
        ]
    ):

        return False

    for index, image in enumerate(images, start=1):

        if image.name != f"frame_{index:04d}.png":

            return False

        if image.stat().st_size < 24:

            return False

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries",
            "stream=width,height,nb_frames,avg_frame_rate",
            "-of", "json",
            str(video)
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        return False

    try:

        from fractions import Fraction

        data = json.loads(result.stdout)

        stream = data["streams"][0]

        expected_width, expected_height = (
            (1080, 1920)
            if quality == "full_hd"
            else (540, 960)
        )

        actual_fps = float(
            Fraction(stream["avg_frame_rate"])
        )

        return (
            stream["width"] == expected_width
            and stream["height"] == expected_height
            and int(stream["nb_frames"]) == len(images)
            and abs(actual_fps - fps) < 0.001
        )

    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        ZeroDivisionError
    ):

        return False


# ==========================================
# RENDERIZADO COMPARTIDO
# ==========================================

def render_scenes(
    options,
    scenes,
    renders,
    output,
    fps
):

    section("RENDERIZADO COMPARTIDO")

    scene_times = []

    scene_names = list(
        dict.fromkeys(
            Path(scene["file"]).stem
            for scene in scenes
        )
    )

    total_scenes = len(scene_names)

    for index, scene_name in enumerate(
        scene_names,
        start=1
    ):

        started = time.perf_counter()

        section(
            f"ESCENA {index}/{total_scenes}: "
            f"{scene_name}"
        )

        # Blender valida y recupera los fotogramas.
        # No se fuerza el renderizado salvo solicitud.

        render_command = [
            BLENDER,
            "-b",
            "-t", "0",
            "--python-exit-code", "1",
            "--python", SCRIPTS["render"],
            "--",
            scene_name,
            "--episode", options.episode,
            "--quality", options.quality
        ]

        if options.force_render:

            render_command.append("--force")

        run(render_command)

        # Ensamblar los fotogramas solamente
        # cuando el video no este actualizado.

        if (
            not options.force_render
            and video_is_current(
                scene_name,
                renders,
                output,
                options.quality,
                fps
            )
        ):

            print(
                "Video actualizado. Omitiendo.",
                flush=True
            )

        else:

            run([
                sys.executable,
                SCRIPTS["video"],
                scene_name,
                "--episode", options.episode,
                "--quality", options.quality
            ])

            if not video_is_current(
                scene_name,
                renders,
                output,
                options.quality,
                fps
            ):

                raise RuntimeError(
                    f"Video renderizado invalido: "
                    f"{scene_name}"
                )

        elapsed = time.perf_counter() - started

        scene_times.append(
            (scene_name, elapsed)
        )

        print("\n" + "-" * 60)

        print(
            f"Escena completada: {scene_name}"
        )

        print(
            f"Tiempo: {format_time(elapsed)}"
        )

        print(
            f"Progreso: "
            f"{index / total_scenes * 100:.1f}%",
            flush=True
        )

    return scene_times


# ==========================================
# POSTPRODUCCION POR IDIOMA
# ==========================================

def postproduce_language(
    options,
    episode_dir,
    renders_output,
    scenes,
    language
):

    section(
        f"POSTPRODUCCION - {language.upper()}"
    )

    language_dir = episode_dir / language

    output_dir = (
        language_dir
        / "output"
        / options.quality
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    quality_args = [
        "--quality", options.quality
    ]

    # ======================================
    # ENSAMBLAR EPISODIO
    # ======================================

    assembled = (
        output_dir / "episode_assembled.mp4"
    )

    scene_videos = [
        renders_output / scene["file"]
        for scene in scenes
    ]

    cached_stage(
        "assembly",
        options,
        language,
        outputs=[assembled],
        dependencies=[
            episode_dir / "episode.json",
            language_dir / "timeline.json",
            language_dir / "narration.wav",
            *scene_videos
        ],
        extra_args=quality_args,
        force=options.force
    )

    # ======================================
    # MEZCLAR AUDIO
    # ======================================

    audio_video = (
        output_dir / "episode_audio.mp4"
    )

    audio_report = (
        output_dir / "audio_timeline.json"
    )

    audio_config_path = (
        episode_dir / "audio.json"
    )

    audio_config = load_json(
        audio_config_path
    )

    audio_assets = []

    for item in audio_config.get("ambience", []):

        audio_assets.append(
            ROOT / "assets" / "audio"
            / "ambience" / item["file"]
        )

    for item in audio_config.get("sfx", []):

        audio_assets.append(
            ROOT / "assets" / "audio"
            / "sfx" / item["file"]
        )

    cached_stage(
        "audio",
        options,
        language,
        outputs=[
            audio_video,
            audio_report
        ],
        dependencies=[
            assembled,
            episode_dir / "episode.json",
            audio_config_path,
            language_dir / "narration.wav",
            language_dir / "timeline.json",
            *audio_assets
        ],
        extra_args=quality_args,
        force=options.force
    )

    # ======================================
    # EDICION FINAL
    # ======================================

    final_video = (
        output_dir / "episode_final.mp4"
    )

    cached_stage(
        "edit",
        options,
        language,
        outputs=[final_video],
        dependencies=[
            audio_video,
            language_dir / "subtitles.ass"
        ],
        extra_args=quality_args,
        force=options.force
    )

    return final_video


# ==========================================
# VALIDACIONES PREVIAS
# ==========================================

def validate_project(
    options,
    episode_dir,
    languages
):

    required = [
        BLENDER,
        episode_dir / "episode.json",
        episode_dir / "storyboard.json",
        episode_dir / "audio.json",
        *SCRIPTS.values()
    ]

    engine_script = (
        ROOT / "voice_engines"
        / f"{options.engine}_engine.py"
    )

    required.append(engine_script)

    if not options.reuse_voice:

        engine_venv = (
            "venv_qwen"
            if options.engine == "qwen"
            else "venv"
        )

        required.append(
            ROOT / engine_venv
            / "Scripts" / "python.exe"
        )

    for language in languages:

        language_dir = episode_dir / language

        required.append(
            language_dir / "script.txt"
        )

        if options.reuse_voice:

            required.append(
                language_dir / "narration.wav"
            )

        if options.engine == "qwen":

            required.append(
                ROOT / "assets" / "voices"
                / language / options.voice
                / "reference.wav"
            )

    for path in required:

        if not path.is_file():

            raise FileNotFoundError(path)

    for executable in ["ffmpeg", "ffprobe"]:

        if shutil.which(executable) is None:

            raise RuntimeError(
                f"{executable} no esta disponible "
                "en el PATH."
            )

    config = load_json(
        episode_dir / "episode.json"
    )

    storyboard = load_json(
        episode_dir / "storyboard.json"
    )

    scenes = storyboard["scenes"]

    if not scenes:

        raise ValueError(
            "El episodio no contiene escenas."
        )

    scene_ids = set()

    for scene in scenes:

        scene_id = scene["id"]

        if scene_id in scene_ids:

            raise ValueError(
                f"ID de escena duplicado: {scene_id}"
            )

        scene_ids.add(scene_id)

        scene_name = Path(
            scene["file"]
        ).stem

        blend = (
            episode_dir / "renders"
            / f"{scene_name}.blend"
        )

        if not blend.is_file():

            raise FileNotFoundError(blend)

    audio_config = load_json(
        episode_dir / "audio.json"
    )

    for category in ["ambience", "sfx"]:

        for item in audio_config.get(category, []):

            asset = (
                ROOT / "assets" / "audio"
                / category / item["file"]
            )

            if not asset.is_file():

                raise FileNotFoundError(asset)

    fps = float(config["fps"])

    if fps != 30:

        raise ValueError(
            "El pipeline actual utiliza 30 FPS."
        )

    return config, scenes


# ==========================================
# COORDINADOR PRINCIPAL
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
        "--voice",
        choices=["storyteller", "explorer"],
        default="storyteller"
    )

    parser.add_argument(
        "--engine",
        choices=["qwen", "kokoro"],
        default="qwen"
    )

    voice_mode = parser.add_mutually_exclusive_group()

    voice_mode.add_argument(
        "--force",
        action="store_true"
    )

    voice_mode.add_argument(
        "--reuse-voice",
        action="store_true"
    )

    parser.add_argument(
        "--force-render",
        action="store_true"
    )

    options = parser.parse_args()

    languages = (
        ["en", "es"]
        if options.language == "all"
        else [options.language]
    )

    episode_dir = EPISODES / options.episode

    renders = episode_dir / "renders"

    renders_output = (
        renders / "full_hd"
        if options.quality == "full_hd"
        else renders
    )

    started = time.perf_counter()

    config, scenes = validate_project(
        options,
        episode_dir,
        languages
    )

    renders_output.mkdir(
        parents=True,
        exist_ok=True
    )

    section(
        "BEYOND THE BYTE - PRODUCTION PIPELINE"
    )

    print(f"Episodio: {options.episode}")
    print(f"Titulo: {config['title']}")
    print(f"Idiomas: {', '.join(languages)}")
    print(f"Calidad: {options.quality}")
    print(f"Motor de voz: {options.engine}")
    print(f"Narrador: {options.voice}")
    print(f"Escenas: {len(scenes)}")
    print(f"Forzar produccion: {options.force}")
    print(f"Forzar render: {options.force_render}")
    print(f"Reutilizar voz: {options.reuse_voice}")

    preparation_times = {}
    postproduction_times = {}
    final_videos = {}

    # ======================================
    # PREPARAR TODOS LOS IDIOMAS
    # ======================================

    for language in languages:

        language_started = time.perf_counter()

        section(
            f"PREPARANDO IDIOMA: {language.upper()}"
        )

        prepare_language(
            options,
            episode_dir,
            language
        )

        preparation_times[language] = (
            time.perf_counter() - language_started
        )

    # ======================================
    # RENDERIZAR UNA SOLA VEZ
    # ======================================

    scene_times = render_scenes(
        options,
        scenes,
        renders,
        renders_output,
        float(config["fps"])
    )

    # ======================================
    # POSTPRODUCCION POR IDIOMA
    # ======================================

    for language in languages:

        language_started = time.perf_counter()

        final_videos[language] = (
            postproduce_language(
                options,
                episode_dir,
                renders_output,
                scenes,
                language
            )
        )

        postproduction_times[language] = (
            time.perf_counter() - language_started
        )

    # ======================================
    # RESUMEN FINAL
    # ======================================

    elapsed = time.perf_counter() - started

    section(
        "PRODUCCION DEL EPISODIO FINALIZADA"
    )

    print("\nPREPARACION")

    for language, duration in preparation_times.items():

        print(
            f"{language.upper()}: "
            f"{format_time(duration)}"
        )

    print("\nRENDERIZADO")

    for name, duration in scene_times:

        print(
            f"{name}: {format_time(duration)}"
        )

    print("\nPOSTPRODUCCION")

    for language, duration in postproduction_times.items():

        print(
            f"{language.upper()}: "
            f"{format_time(duration)}"
        )

    print("\nVIDEOS FINALES")

    for language, path in final_videos.items():

        size_mb = (
            path.stat().st_size / (1024 ** 2)
        )

        print(f"\n{language.upper()}: {path}")
        print(f"Tamano: {size_mb:.2f} MB")

    print("\n" + "-" * 60)

    print(
        f"Tiempo total: {format_time(elapsed)}"
    )

    print(
        f"Escenas procesadas: {len(scene_times)}"
    )

    print(
        f"Idiomas completados: "
        f"{len(final_videos)}/{len(languages)}"
    )

    print("=" * 60)


if __name__ == "__main__":

    try:

        main()

    except subprocess.CalledProcessError as error:

        section("ERROR DE PRODUCCION")

        print(f"Codigo de salida: {error.returncode}")
        print(f"Comando: {error.cmd}")

        sys.exit(1)

    except KeyboardInterrupt:

        print("\nProduccion interrumpida.")

        sys.exit(130)

    except (
        OSError,
        ValueError,
        RuntimeError,
        KeyError,
        TypeError
    ) as error:

        section("ERROR DE PRODUCCION")

        print(error)

        sys.exit(1)

