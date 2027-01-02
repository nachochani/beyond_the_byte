
from kokoro import KPipeline
import soundfile as sf
import numpy as np
from pathlib import Path

pipeline = KPipeline(lang_code="a", device="cpu")

text = """
The Bluetooth symbol on your phone is hiding a thousand-year-old secret. And it all started with a Viking king.
"""

voices = ["am_michael"]

output = Path("output")
output.mkdir(exist_ok=True)

for voice in voices:
    segments = []

    generator = pipeline(
        text,
        voice=voice,
        speed=0.95
    )

    for _, _, audio in generator:
        segments.append(np.asarray(audio))

    full_audio = np.concatenate(segments)

    sf.write(
        output / f"{voice}.wav",
        full_audio,
        24000
    )

    print(f"Audio generado: {voice}.wav")
