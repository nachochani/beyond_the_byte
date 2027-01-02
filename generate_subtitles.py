
import argparse
import json
import re
import time

from pathlib import Path


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"


# ==========================================
# CONFIGURACION VISUAL
# ==========================================

FONT = "Montserrat ExtraBold"
FONT_SIZE = 44

MAX_WORDS = 4
MAX_LINE_CHARS = 16
MAX_LINES = 2
MAX_PAUSE = 0.4

MARGIN_BOTTOM = 160

CYAN_ASS = "&HEED322&"
WHITE_ASS = "&HFFFFFF&"


# ==========================================
# UTILIDADES
# ==========================================

def load_json(path):

    with open(path, encoding="utf-8-sig") as file:

        return json.load(file)


def ass_time(seconds):

    cs = round(max(0, seconds) * 100)

    hours, cs = divmod(cs, 360000)
    minutes, cs = divmod(cs, 6000)
    seconds, cs = divmod(cs, 100)

    return f"{hours}:{minutes:02}:{seconds:02}.{cs:02}"


def display_word(word):

    text = re.sub(
        r"[,.!?;:]+$",
        "",
        word.strip()
    ).upper()

    # Evitar caracteres de control de ASS.
    text = text.replace("{", "(")
    text = text.replace("}", ")")
    text = text.replace("\\", "/")

    return text


# ==========================================
# CORRECCIONES DE TRANSCRIPCION
# ==========================================

def prepare_words(data, episode_dir):

    corrections_path = (
        episode_dir / "word_corrections.json"
    )

    corrections = {}

    if corrections_path.exists():

        corrections = load_json(corrections_path)

        print(
            f"Correcciones de texto: {len(corrections)}"
        )

    words = []

    for item in data["words"]:

        word = item.copy()

        word["word"] = word["word"].strip()

        if not word["word"]:
            continue

        for original, corrected in corrections.items():

            word["word"] = re.sub(
                rf"\b{re.escape(original)}\b",
                lambda match: corrected,
                word["word"],
                flags=re.IGNORECASE
            )

        # Unir palabras compuestas.
        if word["word"].startswith("-") and words:

            words[-1]["word"] += word["word"]

            words[-1]["end"] = max(
                words[-1]["end"],
                word["end"]
            )

        else:

            words.append(word)

    return words


# ==========================================
# CORRECCIONES MANUALES DE TIMESTAMPS
# ==========================================

def apply_timestamp_overrides(words, episode_dir):

    overrides_path = (
        episode_dir / "timestamp_overrides.json"
    )

    if not overrides_path.exists():
        return

    overrides = load_json(overrides_path)

    for correction in overrides:

        found = False

        for word in words:

            same_word = (
                word["word"].strip().casefold()
                == correction["word"].strip().casefold()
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

                found = True

                break

        if not found:

            print(
                "Advertencia: no se encontro "
                f"la correccion para {correction['word']}"
            )


# ==========================================
# VALIDAR Y REPARAR DURACIONES
# ==========================================

def repair_timestamps(words, duration):

    valid_words = []

    for index, word in enumerate(words):

        start = max(
            0.0,
            min(float(word["start"]), duration)
        )

        end = max(
            0.0,
            min(float(word["end"]), duration)
        )

        previous_end = (
            valid_words[-1]["end"]
            if valid_words
            else 0.0
        )

        next_start = (
            min(
                float(words[index + 1]["start"]),
                duration
            )
            if index + 1 < len(words)
            else duration
        )

        if end <= start:

            estimated_duration = min(
                0.45,
                max(0.15, len(word["word"]) * 0.04)
            )

            # Intentar recuperar tiempo hacia atras.
            start = max(
                previous_end,
                end - estimated_duration
            )

            # Si no hay espacio, intentar hacia adelante.
            if end <= start:

                end = min(
                    duration,
                    next_start,
                    start + estimated_duration
                )

        if valid_words:

            start = max(
                start,
                valid_words[-1]["start"]
            )

        if end <= start:

            print(
                "Advertencia: palabra sin tiempo valido: "
                f"{word['word']}"
            )

            continue

        word["start"] = start
        word["end"] = end

        valid_words.append(word)

    return valid_words


# ==========================================
# DISTRIBUCION DE LINEAS
# ==========================================

def split_lines(group):

    lines = [[]]

    for index, word in enumerate(group):

        text = display_word(word["word"])

        current = " ".join(
            display_word(group[i]["word"])
            for i in lines[-1]
        )

        candidate = f"{current} {text}".strip()

        if (
            len(candidate) > MAX_LINE_CHARS
            and lines[-1]
        ):

            lines.append([])

        lines[-1].append(index)

    return lines


# ==========================================
# AGRUPAR PALABRAS
# ==========================================

def group_words(words, duration):

    groups = []
    current = []

    for word in words:

        if word["start"] >= duration:
            break

        if current:

            pause = (
                word["start"]
                - current[-1]["end"]
            )

            candidate = current + [word]

            if (
                pause > MAX_PAUSE
                or len(split_lines(candidate)) > MAX_LINES
            ):

                groups.append(current)
                current = []

        current.append(word)

        if (
            len(current) >= MAX_WORDS
            or word["word"].endswith(
                (".", ",", "!", "?", ";", ":")
            )
        ):

            groups.append(current)
            current = []

    if current:

        groups.append(current)

    return groups


# ==========================================
# CABECERA ASS
# ==========================================

def create_header():

    return f"""[Script Info]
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
# GENERAR EVENTOS DINAMICOS
# ==========================================

def create_events(groups, duration):

    events = []

    for group_index, group in enumerate(groups):

        lines = split_lines(group)

        for index, active in enumerate(group):

            start = active["start"]

            if index + 1 < len(group):

                end = group[index + 1]["start"]

            else:

                end = active["end"]

                # Evitar superposicion con el siguiente bloque.
                if group_index + 1 < len(groups):

                    end = min(
                        end,
                        groups[group_index + 1][0]["start"]
                    )

            end = min(end, duration)

            if round(end * 100) <= round(start * 100):
                continue

            formatted_lines = []

            for line in lines:

                parts = []

                line_length = len(
                    " ".join(
                        display_word(group[i]["word"])
                        for i in line
                    )
                )

                # Reducir horizontalmente lineas largas.
                scale = min(
                    100,
                    round(
                        100 * MAX_LINE_CHARS
                        / max(1, line_length)
                    )
                )

                for i in line:

                    text = display_word(
                        group[i]["word"]
                    )

                    color = (
                        CYAN_ASS
                        if i == index
                        else WHITE_ASS
                    )

                    parts.append(
                        f"{{\\c{color}\\fscx{scale}}}{text}"
                    )

                formatted_lines.append(
                    " ".join(parts)
                )

            text = r"\N".join(formatted_lines)

            events.append(
                f"Dialogue: 0,{ass_time(start)},"
                f"{ass_time(end)},Default,,0,0,0,,{text}"
            )

    return events


# ==========================================
# GENERADOR PRINCIPAL
# ==========================================

def generate_subtitles(episode, language, force):

    episode_dir = EPISODES / episode / language

    timestamps = episode_dir / "refined_timestamps.json"
    output = episode_dir / "subtitles.ass"

    if not timestamps.is_file():

        raise FileNotFoundError(timestamps)

    if output.exists() and not force:

        print(f"\nLos subtitulos ya existen: {output}")
        print("Usa --force para regenerarlos.")

        return

    start = time.perf_counter()

    print("\n" + "=" * 55)
    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print("=" * 55)

    data = load_json(timestamps)

    duration = float(data["duration"])

    if duration <= 0:

        raise ValueError("Duracion de audio invalida.")

    words = prepare_words(
        data,
        episode_dir
    )

    apply_timestamp_overrides(
        words,
        episode_dir
    )

    words = repair_timestamps(
        words,
        duration
    )

    groups = group_words(
        words,
        duration
    )

    events = create_events(
        groups,
        duration
    )

    if not events:

        raise RuntimeError(
            "No se generaron eventos de subtitulos."
        )

    header = create_header()

    temp_output = output.with_suffix(".ass.tmp")

    temp_output.write_text(
        header + "\n".join(events) + "\n",
        encoding="utf-8"
    )

    temp_output.replace(output)

    elapsed = time.perf_counter() - start

    print("\nSubtitulos generados correctamente.")
    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print(f"Duracion: {duration:.2f} s")
    print(f"Palabras: {len(words)}")
    print(f"Bloques: {len(groups)}")
    print(f"Eventos: {len(events)}")
    print(f"Tiempo: {elapsed:.3f} s")
    print(f"Archivo: {output}")


# ==========================================
# ARGUMENTOS
# ==========================================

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

    for language in languages:

        timestamps = (
            EPISODES
            / args.episode
            / language
            / "refined_timestamps.json"
        )

        if not timestamps.is_file():

            raise FileNotFoundError(timestamps)

    for language in languages:

        generate_subtitles(
            episode=args.episode,
            language=language,
            force=args.force
        )

    print("\nProceso de subtitulos finalizado.")


if __name__ == "__main__":
    main()

