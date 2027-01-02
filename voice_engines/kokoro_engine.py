
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline


SAMPLE_RATE = 24000
SPEED = 0.95

LANGUAGES = {
    "en": "a",
    "es": "e"
}

VOICES = {
    "en": {
        "storyteller": "am_michael",
        "explorer": "am_liam"
    },
    "es": {
        "storyteller": "em_alex",
        "explorer": "em_santa"
    }
}


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--script", required=True)
    parser.add_argument("--output", required=True)

    parser.add_argument(
        "--language",
        choices=["en", "es"],
        required=True
    )

    parser.add_argument(
        "--voice",
        choices=["explorer", "storyteller"],
        required=True
    )

    args = parser.parse_args()

    script = Path(args.script)
    output = Path(args.output)

    text = script.read_text(encoding="utf-8-sig")
    text = " ".join(text.split())

    if not text:
        raise ValueError("El guion esta vacio.")

    voice = VOICES[args.language][args.voice]

    print(f"Motor: Kokoro")
    print(f"Voz: {voice}")

    pipeline = KPipeline(
        lang_code=LANGUAGES[args.language],
        device="cpu"
    )

    segments = []

    for _, _, audio in pipeline(
        text,
        voice=voice,
        speed=SPEED
    ):
        segments.append(np.asarray(audio))

    if not segments:
        raise RuntimeError("No se genero audio.")

    full_audio = np.concatenate(segments)

    output.parent.mkdir(parents=True, exist_ok=True)

    sf.write(
        str(output),
        full_audio,
        SAMPLE_RATE,
        subtype="PCM_16"
    )

    duration = len(full_audio) / SAMPLE_RATE

    print(f"Audio generado: {output}")
    print(f"Duracion: {duration:.2f} segundos")


if __name__ == "__main__":
    main()
