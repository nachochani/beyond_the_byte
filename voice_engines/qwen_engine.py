
import argparse
import time
from pathlib import Path

import numpy as np
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel


ROOT = Path(__file__).resolve().parent.parent
VOICES = ROOT / "assets" / "voices"

MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"

DEVICE = "cpu"
DTYPE = torch.float32

SEED = 2026
TEMPERATURE = 1.0

LANGUAGES = {
    "en": "English",
    "es": "Spanish"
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

    reference = (
        VOICES /
        args.language /
        args.voice /
        "reference.wav"
    )

    if not reference.is_file():
        raise FileNotFoundError(reference)

    text = script.read_text(encoding="utf-8-sig")
    text = " ".join(text.split())

    if not text:
        raise ValueError("El guion esta vacio.")

    print("\nMotor: Qwen3-TTS 1.7B")
    print(f"Idioma: {args.language}")
    print(f"Narrador: {args.voice}")
    print(f"Seed: {SEED}")
    print(f"Temperatura: {TEMPERATURE}")
    print(f"Referencia: {reference}")

    print("\nCargando modelo...")

    load_start = time.perf_counter()

    model = Qwen3TTSModel.from_pretrained(
        MODEL_ID,
        device_map=DEVICE,
        dtype=DTYPE,
        attn_implementation="sdpa"
    )

    print(
        f"Modelo cargado en "
        f"{time.perf_counter() - load_start:.2f} s"
    )

    print("\nProcesando referencia vocal...")

    torch.manual_seed(SEED)

    voice_prompt = model.create_voice_clone_prompt(
        ref_audio=str(reference),
        x_vector_only_mode=True
    )

    torch.manual_seed(SEED)

    print("\nGenerando narracion...")

    start = time.perf_counter()

    wavs, sr = model.generate_voice_clone(
        text=text,
        language=LANGUAGES[args.language],
        voice_clone_prompt=voice_prompt,
        temperature=TEMPERATURE
    )

    elapsed = time.perf_counter() - start

    audio = np.asarray(wavs[0])

    if audio.size == 0:
        raise RuntimeError("El audio generado esta vacio.")

    if not np.isfinite(audio).all():
        raise RuntimeError("El audio contiene valores invalidos.")

    if np.max(np.abs(audio)) < 0.00001:
        raise RuntimeError("El audio generado es silencioso.")

    duration = len(audio) / sr

    output.parent.mkdir(parents=True, exist_ok=True)

    sf.write(
        str(output),
        audio,
        sr,
        subtype="PCM_16"
    )

    print("\nNarracion generada correctamente.")
    print(f"Archivo: {output}")
    print(f"Duracion: {duration:.2f} segundos")
    print(f"Tiempo de generacion: {elapsed:.2f} segundos")
    print(f"RTF: {elapsed / duration:.2f}")


if __name__ == "__main__":
    main()
