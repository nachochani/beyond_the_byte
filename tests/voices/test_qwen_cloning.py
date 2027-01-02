
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel


ROOT = Path(__file__).resolve().parent
VOICES = ROOT / "assets" / "voices"

MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"

LANGUAGES = {
    "en": "English",
    "es": "Spanish"
}


TEXTS = {
    "en": {
        "explorer": (
            "You know those little black and white squares "
            "you scan with your phone? "
            "Well, here's something you probably didn't know. "
            "They were originally invented to track car parts! "
            "Back in 1994, traditional barcodes could barely "
            "store enough information to identify automotive components. "
            "So a Japanese engineer named Masahiro Hara "
            "came up with a clever solution. "
            "Instead of storing information in just one direction, "
            "his new code could store it in two. "
            "And the best part? "
            "The technology was made available without licensing fees. "
            "Today, we use QR codes to pay for things, "
            "open websites and even order food. "
            "Not bad for something designed to track car parts, right?"
        ),
        "storyteller": (
            "The Bluetooth symbol on your phone is hiding "
            "a thousand-year-old secret. "
            "And it all started with a Viking king. "
            "In the tenth century, a Danish king named Harald Bluetooth "
            "was known for uniting parts of Scandinavia. "
            "Fast forward to nineteen ninety-six. "
            "An Intel engineer named Jim Kardach suggested Bluetooth "
            "as the temporary name for a new wireless technology. "
            "Just as Harald united people, "
            "Bluetooth would unite electronic devices. "
            "But the name stuck. "
            "And here's the coolest part. "
            "The Bluetooth logo combines two ancient runes "
            "representing Harald's initials, H and B. "
            "So every time you connect your wireless headphones, "
            "you're carrying a little piece of Viking history."
        )
    },
    "es": {
        "explorer": (
            "¿Conoces esos pequeños cuadrados blancos y negros "
            "que escaneas con tu celular? "
            "Bueno, hay algo que seguramente no sabías. "
            "¡Originalmente se inventaron para identificar "
            "piezas de automóviles! "
            "En mil novecientos noventa y cuatro, "
            "los códigos de barras tradicionales tenían muchas limitaciones. "
            "Así que un ingeniero japonés llamado Masahiro Hara "
            "encontró una solución bastante ingeniosa. "
            "En lugar de almacenar información en una sola dirección, "
            "su nuevo código podía hacerlo en dos. "
            "¿Y lo mejor de todo? "
            "La tecnología se puso a disposición sin pagar licencias. "
            "Hoy utilizamos los códigos QR para pagar, "
            "entrar a páginas web e incluso pedir comida. "
            "Nada mal para un invento diseñado para identificar "
            "piezas de automóviles, ¿no?"
        ),
        "storyteller": (
            "El símbolo de Bluetooth que aparece en tu teléfono "
            "esconde un secreto de hace más de mil años. "
            "Y todo comenzó con un rey vikingo. "
            "En el siglo diez, un rey danés llamado Harald Bluetooth "
            "era conocido por unificar parte de Escandinavia. "
            "Avancemos hasta mil novecientos noventa y seis. "
            "Un ingeniero de Intel llamado Jim Kardach "
            "propuso Bluetooth como nombre provisional "
            "para una nueva tecnología inalámbrica. "
            "Del mismo modo que Harald unió a distintos pueblos, "
            "Bluetooth uniría dispositivos electrónicos. "
            "Pero aquel nombre provisional terminó siendo definitivo. "
            "Y aquí viene lo más fascinante. "
            "El símbolo de Bluetooth combina dos antiguas runas "
            "que representan las iniciales de Harald. "
            "Así que cada vez que conectas tus auriculares inalámbricos, "
            "llevas contigo un pequeño fragmento de la historia vikinga."
        )
    }
}



def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--language",
        choices=["en", "es"],
        default="en"
    )

    parser.add_argument(
        "--voice",
        choices=["explorer", "storyteller"],
        default="explorer"
    )

    parser.add_argument(
        "--mode",
        choices=["xvector", "icl", "both"],
        default="both"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=2026
    )

    parser.add_argument(
        "--temperature",
        type=float,
        default=1.0
    )

    args = parser.parse_args()

    voice_dir = VOICES / args.language / args.voice

    reference = voice_dir / "reference.wav"
    transcript = voice_dir / "transcript.txt"

    if not reference.is_file():
        raise FileNotFoundError(reference)

    reference_text = ""

    if args.mode in ["icl", "both"]:
        if not transcript.is_file():
            raise FileNotFoundError(transcript)

        reference_text = transcript.read_text(
            encoding="utf-8-sig"
        ).strip()

        if not reference_text:
            raise ValueError("El transcript esta vacio.")

    text = TEXTS[args.language][args.voice]

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_dir = (
        VOICES / "tests" /
        args.language / args.voice / run_id
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    print("\nCargando Qwen3-TTS 1.7B Base...")

    load_start = time.perf_counter()

    model = Qwen3TTSModel.from_pretrained(
        MODEL_ID,
        device_map="cpu",
        dtype=torch.float32,
        attn_implementation="sdpa"
    )

    print(
        f"Modelo cargado en "
        f"{time.perf_counter() - load_start:.2f} s"
    )

    modes = (
        ["xvector", "icl"]
        if args.mode == "both"
        else [args.mode]
    )

    results = []

    for index, mode in enumerate(modes, start=1):

        print(f"\n[{index}/{len(modes)}] {mode.upper()}")

        torch.manual_seed(args.seed)

        if mode == "xvector":
            voice_prompt = model.create_voice_clone_prompt(
                ref_audio=str(reference),
                x_vector_only_mode=True
            )
        else:
            voice_prompt = model.create_voice_clone_prompt(
                ref_audio=str(reference),
                ref_text=reference_text,
                x_vector_only_mode=False
            )

        torch.manual_seed(args.seed)

        start = time.perf_counter()

        wavs, sr = model.generate_voice_clone(
            text=text,
            language=LANGUAGES[args.language],
            voice_clone_prompt=voice_prompt,
            temperature=args.temperature
        )

        elapsed = time.perf_counter() - start

        audio = wavs[0]
        duration = len(audio) / sr

        filename = (
            f"{mode}_seed_{args.seed}"
            f"_temp_{args.temperature}.wav"
        )

        output_file = output_dir / filename

        sf.write(
            str(output_file),
            audio,
            sr,
            subtype="PCM_16"
        )

        result = {
            "mode": mode,
            "seed": args.seed,
            "temperature": args.temperature,
            "generation_seconds": round(elapsed, 2),
            "audio_seconds": round(duration, 2),
            "sample_rate": sr,
            "real_time_factor": (
                round(elapsed / duration, 2)
                if duration > 0 else None
            ),
            "file": filename
        }

        results.append(result)

        report = {
            "model": MODEL_ID,
            "device": "cpu",
            "dtype": "float32",
            "language": args.language,
            "voice": args.voice,
            "reference": str(reference),
            "reference_text": reference_text,
            "generated_text": text,
            "results": results
        }

        (output_dir / "results.json").write_text(
            json.dumps(
                report,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        print(f"Generacion: {elapsed:.2f} s")
        print(f"Duracion: {duration:.2f} s")
        print(f"Guardado: {output_file.name}")

    print("\nTodas las pruebas finalizadas.")
    print(f"Resultados disponibles en:\n{output_dir}")


if __name__ == "__main__":
    main()
