
import numpy as np
import soundfile as sf

from pathlib import Path
from kokoro import KPipeline


ROOT = Path(__file__).resolve().parent

OUTPUT = ROOT / "voice_tests"
OUTPUT.mkdir(exist_ok=True)

SAMPLE_RATE = 24000


# ==========================================
# CONFIGURACION DE VOCES
# ==========================================

LANGUAGES = {
    "en_us": {
        "lang_code": "a",
        "voices": [
            "am_michael",
            "am_fenrir",
            "am_puck",
            "am_liam",
            "am_santa",
            "af_heart",
            "af_bella"
        ]
    },

    "en_uk": {
        "lang_code": "b",
        "voices": [
            "bm_fable"
        ]
    },

    "es": {
        "lang_code": "e",
        "voices": [
            "em_alex",
            "em_santa",
            "ef_dora"
        ]
    }
}


# ==========================================
# TEXTOS DE PRUEBA
# ==========================================

TEXTS = {
    "en": (
        "The Bluetooth symbol on your phone "
        "is hiding a thousand-year-old secret. "
        "And it all started with a Viking king. "
        "But here's the coolest part. "
        "His initials are hidden inside "
        "the Bluetooth logo itself."
    ),

    "es": (
        "El símbolo de Bluetooth de tu celular "
        "esconde un secreto de hace más de mil años. "
        "Y todo comenzó con un rey vikingo. "
        "Pero aquí viene lo más increíble. "
        "Sus iniciales están escondidas "
        "en el propio logo de Bluetooth."
    )
}


# ==========================================
# VELOCIDADES
# ==========================================

SPEEDS = [1.0]


# ==========================================
# GENERAR MUESTRAS
# ==========================================

success = 0
failed = 0

for language, config in LANGUAGES.items():

    print("\n" + "=" * 50)
    print(f"IDIOMA: {language}")
    print("=" * 50)

    folder = OUTPUT / language
    folder.mkdir(exist_ok=True)

    text_key = "es" if language == "es" else "en"

    text = TEXTS[text_key]

    pipeline = KPipeline(
        lang_code=config["lang_code"],
        device="cpu"
    )

    for voice in config["voices"]:

        for speed in SPEEDS:

            filename = f"{voice}_{speed:.2f}.wav"

            output = folder / filename

            if output.exists():
                print(f"Ya existe: {filename}")
                continue

            print(f"\nGenerando: {filename}")

            try:

                generator = pipeline(
                    text,
                    voice=voice,
                    speed=speed
                )

                chunks = []

                for _, _, audio in generator:

                    if audio is not None:

                        if hasattr(audio, "detach"):
                            audio = audio.detach().cpu().numpy()

                        chunks.append(np.asarray(audio))

                if not chunks:
                    raise ValueError("No se genero audio")

                audio = np.concatenate(chunks)

                sf.write(
                    str(output),
                    audio,
                    SAMPLE_RATE
                )

                duration = len(audio) / SAMPLE_RATE

                print(f"Duracion: {duration:.2f}s")
                print(f"Guardado: {output.name}")

                success += 1

            except Exception as error:

                print(f"ERROR: {error}")
                failed += 1


# ==========================================
# RESUMEN
# ==========================================

print("\n" + "=" * 50)
print("PRUEBAS DE VOCES FINALIZADAS")
print("=" * 50)

print(f"Muestras generadas: {success}")
print(f"Errores: {failed}")
print(f"Carpeta: {OUTPUT}")
