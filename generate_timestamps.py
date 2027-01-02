
import argparse
import json
import time
from pathlib import Path

from faster_whisper import WhisperModel


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"

MODELS = {
    "en": "base.en",
    "es": "small"
}

DEVICE = "cpu"
COMPUTE_TYPE = "int8"


def generate_timestamps(episode, language, force):

    episode_dir = EPISODES / episode / language

    audio = episode_dir / "narration.wav"
    output = episode_dir / "timestamps.json"

    if not audio.is_file():
        raise FileNotFoundError(audio)

    if output.exists() and not force:
        print(f"\nLos timestamps ya existen: {output}")
        print("Usa --force para regenerarlos.")
        return

    model_name = MODELS[language]

    print("\n" + "=" * 55)
    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print(f"Modelo: {model_name}")
    print(f"Audio: {audio}")
    print("=" * 55)

    start = time.perf_counter()

    print("\nCargando modelo Whisper...")

    model = WhisperModel(
        model_name,
        device=DEVICE,
        compute_type=COMPUTE_TYPE
    )

    print("\nAnalizando narracion...")

    script_path = episode_dir / "script.txt"

    script_text = (
        script_path.read_text(encoding="utf-8-sig")
        if script_path.exists()
        else None
    )

    segments, info = model.transcribe(
        str(audio),
        language=language,
        beam_size=5,
        word_timestamps=True,
        vad_filter=False,
        initial_prompt=script_text
    )

    data = {
        "language": info.language,
        "duration": info.duration,
        "segments": [],
        "words": []
    }

    for segment in segments:

        data["segments"].append({
            "start": round(segment.start, 3),
            "end": round(segment.end, 3),
            "text": segment.text.strip()
        })

        print(
            f"[{segment.start:.2f} - "
            f"{segment.end:.2f}] "
            f"{segment.text.strip()}"
        )

        for word in segment.words or []:

            data["words"].append({
                "word": word.word.strip(),
                "start": round(word.start, 3),
                "end": round(word.end, 3)
            })

    if not data["words"]:
        raise RuntimeError(
            "No se detectaron palabras en la narracion."
        )

    # Guardar primero en un archivo temporal.
    temp_output = output.with_suffix(".json.tmp")

    temp_output.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    # Reemplazar el archivo cuando termine correctamente.
    temp_output.replace(output)

    elapsed = time.perf_counter() - start

    print("\nMarcas de tiempo generadas correctamente.")
    print(f"Archivo: {output}")
    print(f"Duracion del audio: {info.duration:.2f} s")
    print(f"Segmentos: {len(data['segments'])}")
    print(f"Palabras: {len(data['words'])}")
    print(f"Tiempo de procesamiento: {elapsed:.2f} s")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("episode")

    parser.add_argument(
        "--language",
        choices=["en", "es", "all"],
        default="en"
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

    # Verificar todos los audios antes de comenzar.
    for language in languages:

        audio = (
            EPISODES /
            args.episode /
            language /
            "narration.wav"
        )

        if not audio.is_file():
            raise FileNotFoundError(audio)

    start = time.perf_counter()

    for language in languages:

        generate_timestamps(
            episode=args.episode,
            language=language,
            force=args.force
        )

    elapsed = time.perf_counter() - start

    print("\n" + "=" * 55)
    print("Proceso de timestamps finalizado.")
    print(f"Tiempo total: {elapsed:.2f} segundos")
    print("=" * 55)


if __name__ == "__main__":
    main()

