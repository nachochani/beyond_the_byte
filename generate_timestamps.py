
import json
from pathlib import Path
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent
EPISODE = ROOT / "episodes" / "001_bluetooth"

AUDIO = EPISODE / "narration.wav"
OUTPUT = EPISODE / "timestamps.json"

if not AUDIO.exists():
    raise FileNotFoundError(AUDIO)

# Cargar modelo de reconocimiento de voz
model = WhisperModel(
    "base.en",
    device="cpu",
    compute_type="int8"
)

print("Analizando narracion...")

segments, info = model.transcribe(
    str(AUDIO),
    language="en",
    beam_size=5,
    word_timestamps=True,
    vad_filter=False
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

with open(OUTPUT, "w", encoding="utf-8") as file:

    json.dump(
        data,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\nMarcas de tiempo generadas:")
print(OUTPUT)
