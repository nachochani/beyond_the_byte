

import json
import sys
import re

from pathlib import Path

ROOT = Path(__file__).resolve().parent

episode_name = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "001_bluetooth"
)

EPISODE = ROOT / "episodes" / episode_name

with open(EPISODE / "timestamps.json", encoding="utf-8") as f:
    data = json.load(f)

DURATION = data["duration"]
OUTPUT = EPISODE / "subtitles.ass"


# ==========================================
# CONFIGURACION
# ==========================================

FONT = "Montserrat ExtraBold"
FONT_SIZE = 44

MAX_WORDS = 4
MAX_LINE_CHARS = 16

MARGIN_BOTTOM = 160

CYAN = "&H22D3EE"

# ASS utiliza formato BGR
CYAN_ASS = "&HEED322&"
WHITE_ASS = "&HFFFFFF&"


# ==========================================
# CORREGIR PALABRAS
# ==========================================

corrections = {
    "Harold": "Harald",
    "Cardich": "Kardach"
}

words = []

for item in data["words"]:

    word = item.copy()

    for original, corrected in corrections.items():

        word["word"] = re.sub(
            rf"\b{re.escape(original)}\b",
            corrected,
            word["word"],
            flags=re.IGNORECASE
        )

    # Unir palabras compuestas
    if word["word"].startswith("-") and words:

        words[-1]["word"] += word["word"]
        words[-1]["end"] = word["end"]

    else:

        words.append(word)


# ==========================================
# CORRECCIONES MANUALES DE TIMESTAMPS
# ==========================================

overrides_path = EPISODE / "timestamp_overrides.json"

if overrides_path.exists():

    with open(overrides_path, encoding="utf-8") as f:
        overrides = json.load(f)

    for correction in overrides:

        for word in words:

            same_word = (
                word["word"].strip().lower()
                == correction["word"].strip().lower()
            )

            same_timestamp = (
                abs(
                    word["start"]
                    - correction["original_start"]
                ) < 0.01
            )

            if same_word and same_timestamp:

                print(
                    f"Corrigiendo {word['word']}: "
                    f"{word['start']:.2f} - "
                    f"{word['end']:.2f} -> "
                    f"{correction['start']:.2f} - "
                    f"{correction['end']:.2f}"
                )

                word["start"] = correction["start"]
                word["end"] = correction["end"]

                break


# ==========================================
# CORREGIR DURACIONES INVALIDAS
# ==========================================

for index, word in enumerate(words):

    if word["end"] <= word["start"]:

        previous_end = (
            words[index - 1]["end"]
            if index > 0
            else 0
        )

        estimated_duration = min(
            0.45,
            max(0.15, len(word["word"]) * 0.04)
        )

        word["start"] = max(
            previous_end,
            word["end"] - estimated_duration
        )


# ==========================================
# FUNCIONES
# ==========================================

def ass_time(seconds):

    cs = round(max(0, seconds) * 100)

    hours, cs = divmod(cs, 360000)
    minutes, cs = divmod(cs, 6000)
    seconds, cs = divmod(cs, 100)

    return f"{hours}:{minutes:02}:{seconds:02}.{cs:02}"


def display_word(word):

    return re.sub(
        r"[,.!?;:]+$",
        "",
        word
    ).upper()


def split_lines(group):

    lines = [[]]

    for index, word in enumerate(group):

        text = display_word(word["word"])

        current = " ".join(
            display_word(group[i]["word"])
            for i in lines[-1]
        )

        candidate = f"{current} {text}".strip()

        if len(candidate) > MAX_LINE_CHARS and lines[-1]:

            lines.append([])

        lines[-1].append(index)

    return lines


# ==========================================
# CABECERA ASS
# ==========================================

header = f"""[Script Info]
Title: Beyond the Byte
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{FONT},{FONT_SIZE},&H00FFFFFF,&H00EED322,&H00100F0B,&H80000000,-1,0,0,0,100,100,0,0,1,3,1.5,2,55,75,{MARGIN_BOTTOM},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


# ==========================================
# AGRUPAR PALABRAS
# ==========================================

groups = []
current = []

for word in words:

    if word["start"] >= DURATION:

        break

    if current:

        pause = word["start"] - current[-1]["end"]

        candidate = current + [word]

        if pause > 0.4 or len(split_lines(candidate)) > 2:

            groups.append(current)
            current = []

    current.append(word)

    if (
        len(current) >= MAX_WORDS
        or word["word"].endswith((".", ",", "!", "?"))
    ):

        groups.append(current)
        current = []

if current:

    groups.append(current)


# ==========================================
# GENERAR SUBTITULOS DINAMICOS
# ==========================================

events = []

for group in groups:

    lines = split_lines(group)

    for index, active in enumerate(group):

        start = active["start"]

        if index + 1 < len(group):

            end = group[index + 1]["start"]

        else:

            end = active["end"]

        end = min(end, DURATION)

        if end <= start:

            continue

        formatted_lines = []

        for line in lines:

            parts = []

            for i in line:

                text = display_word(group[i]["word"])

                color = (
                    CYAN_ASS
                    if i == index
                    else WHITE_ASS
                )

                parts.append(
                    f"{{\\c{color}}}{text}"
                )

            formatted_lines.append(
                " ".join(parts)
            )

        text = r"\N".join(formatted_lines)

        events.append(
            f"Dialogue: 0,{ass_time(start)},"
            f"{ass_time(end)},Default,,0,0,0,,{text}"
        )


# ==========================================
# GUARDAR ARCHIVO
# ==========================================

OUTPUT.write_text(
    header + "\n".join(events) + "\n",
    encoding="utf-8"
)

print("\nSubtitulos generados correctamente")
print(f"Episodio: {episode_name}")
print(f"Palabras: {len(words)}")
print(f"Bloques: {len(groups)}")
print(f"Eventos: {len(events)}")
print(f"Archivo: {OUTPUT}")
