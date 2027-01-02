
from pathlib import Path
import subprocess

import numpy as np
import soundfile as sf
from kokoro import KPipeline


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "voice_tests_directed"
OUTPUT.mkdir(exist_ok=True)

SAMPLE_RATE = 24000

LANGUAGES = {
    "en": {
        "lang_code": "a",
        "voices": ["am_liam", "af_heart"],
        "segments": [
            ("See that Bluetooth symbol on your phone?", 1.05, 250),
            ("It's hiding a secret...", 0.95, 300),
            ("A thousand years old.", 0.95, 400),
            ("And believe it or not...", 1.05, 150),
            ("It all started with a Viking king!", 1.00, 350),
        ]
    },
    "es": {
        "lang_code": "e",
        "voices": ["em_alex", "em_santa", "ef_dora"],
        "segments": [
            ("¿Ves ese símbolo de Bluetooth en tu celular?", 1.05, 250),
            ("Esconde un secreto...", 0.95, 300),
            ("De hace más de mil años.", 0.95, 400),
            ("Y aunque no lo creas...", 1.05, 150),
            ("¡Todo comenzó con un rey vikingo!", 1.00, 350),
        ]
    }
}


def generate_audio(pipeline, text, voice, speed):

    chunks = []

    for _, _, audio in pipeline(
        text,
        voice=voice,
        speed=speed
    ):
        if audio is not None:
            chunks.append(
                audio.detach().cpu().numpy()
            )

    if not chunks:
        raise RuntimeError("No se genero audio")

    return np.concatenate(chunks).astype(np.float32)


def trim_silence(audio, threshold=0.005):

    active = np.flatnonzero(
        np.abs(audio) > threshold
    )

    if len(active) == 0:
        return audio

    padding = int(SAMPLE_RATE * 0.04)

    start = max(0, active[0] - padding)
    end = min(len(audio), active[-1] + padding + 1)

    return audio[start:end]


def silence(milliseconds):

    samples = int(
        SAMPLE_RATE * milliseconds / 1000
    )

    return np.zeros(samples, dtype=np.float32)


def enhance_audio(source, destination):

    filters = (
        "highpass=f=75,"
        "equalizer=f=180:t=q:w=1:g=1.5,"
        "equalizer=f=3000:t=q:w=1:g=2,"
        "acompressor=threshold=0.125:"
        "ratio=2.5:attack=15:release=120,"
        "loudnorm=I=-16:TP=-1.5:LRA=7"
    )

    subprocess.run([
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-i", str(source),
        "-af", filters,
        "-ar", str(SAMPLE_RATE),
        str(destination)
    ], check=True)


for language, config in LANGUAGES.items():

    folder = OUTPUT / language
    folder.mkdir(exist_ok=True)

    pipeline = KPipeline(
        lang_code=config["lang_code"],
        device="cpu"
    )

    segments = config["segments"]

    for voice in config["voices"]:

        print(f"\nProbando voz: {voice}")

        # VERSION 1: ORIGINAL

        original_text = " ".join(
            segment[0] for segment in segments
        )

        original = generate_audio(
            pipeline,
            original_text,
            voice,
            1.0
        )

        original_path = folder / f"{voice}_original.wav"

        sf.write(
            original_path,
            original,
            SAMPLE_RATE
        )

        # VERSION 2: DIRECTED

        parts = []

        for text, speed, pause in segments:

            print(f"Generando: {text}")

            audio = generate_audio(
                pipeline,
                text,
                voice,
                speed
            )

            audio = trim_silence(audio)

            parts.append(audio)
            parts.append(silence(pause))

        directed = np.concatenate(parts)

        directed_path = folder / f"{voice}_directed.wav"

        sf.write(
            directed_path,
            directed,
            SAMPLE_RATE
        )

        # VERSION 3: ENHANCED

        enhanced_path = folder / f"{voice}_enhanced.wav"

        enhance_audio(
            directed_path,
            enhanced_path
        )

        print(f"Pruebas completadas: {voice}")


print("\nTodas las pruebas finalizadas.")
print(f"Archivos guardados en: {OUTPUT}")
