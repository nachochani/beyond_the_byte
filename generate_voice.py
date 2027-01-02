
import argparse
import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent

EPISODES = ROOT / "episodes"
ENGINES = ROOT / "voice_engines"

ENGINE_CONFIG = {
    "qwen": {
        "python": ROOT / "venv_qwen" / "Scripts" / "python.exe",
        "script": ENGINES / "qwen_engine.py"
    },
    "kokoro": {
        "python": ROOT / "venv" / "Scripts" / "python.exe",
        "script": ENGINES / "kokoro_engine.py"
    }
}


def generate(episode, language, voice, engine, force):

    episode_dir = EPISODES / episode
    language_dir = episode_dir / language

    script = language_dir / "script.txt"
    output = language_dir / "narration.wav"

    config = ENGINE_CONFIG[engine]

    for file in [
        script,
        config["python"],
        config["script"]
    ]:
        if not file.is_file():
            raise FileNotFoundError(file)

    if output.exists() and not force:
        print(f"\nLa narracion ya existe: {output}")
        print("Usa --force para regenerarla.")
        return

    print("\n" + "=" * 55)
    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print(f"Narrador: {voice}")
    print(f"Motor: {engine}")
    print("=" * 55)

    command = [
        str(config["python"]),
        str(config["script"]),
        "--script", str(script),
        "--output", str(output),
        "--language", language,
        "--voice", voice
    ]

    subprocess.run(
        command,
        cwd=ROOT,
        check=True
    )

    if not output.is_file() or output.stat().st_size <= 44:
        raise RuntimeError(
            f"No se genero un archivo de audio valido: {output}"
        )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("episode")

    parser.add_argument(
        "--language",
        choices=["en", "es", "all"],
        default="en"
    )

    parser.add_argument(
        "--voice",
        choices=["explorer", "storyteller"],
        default="storyteller"
    )

    parser.add_argument(
        "--engine",
        choices=["qwen", "kokoro"],
        default="qwen"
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

    # Verificar todos los guiones antes de generar.
    for language in languages:
        script = (
            EPISODES /
            args.episode /
            language /
            "script.txt"
        )

        if not script.is_file():
            raise FileNotFoundError(script)

    start = time.perf_counter()

    for language in languages:
        generate(
            episode=args.episode,
            language=language,
            voice=args.voice,
            engine=args.engine,
            force=args.force
        )

    elapsed = time.perf_counter() - start

    print("\n" + "=" * 55)
    print("Proceso de narracion finalizado.")
    print(f"Tiempo total: {elapsed / 60:.2f} minutos")
    print("=" * 55)


if __name__ == "__main__":
    main()

