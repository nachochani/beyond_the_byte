
import argparse
import json
import re
import time
import unicodedata

from pathlib import Path
from difflib import SequenceMatcher
from num2words import num2words


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"

MAX_GROUP = 6
GAP_COST = 0.9


# ==========================================
# NORMALIZACION
# ==========================================

def normalize(text):

    text = text.casefold().replace("&", "and")

    text = unicodedata.normalize("NFKD", text)

    return "".join(
        char for char in text
        if char.isalnum()
    )


def numeric_variants(text, language):

    variants = {normalize(text)}

    cleaned = text.strip().casefold()

    cleaned = re.sub(
        r"[.,!?;:]+$",
        "",
        cleaned
    )

    ordinal = re.fullmatch(
        r"(\d+)(st|nd|rd|th)",
        cleaned
    )

    if ordinal and language == "en":

        number = int(ordinal.group(1))

        variants.add(
            normalize(
                num2words(
                    number,
                    lang="en",
                    to="ordinal"
                )
            )
        )

    elif cleaned.isdigit():

        number = int(cleaned)

        variants.add(
            normalize(
                num2words(
                    number,
                    lang=language
                )
            )
        )

        if language == "en" and 1000 <= number <= 2099:

            variants.add(
                normalize(
                    num2words(
                        number,
                        lang="en",
                        to="year"
                    )
                )
            )

    return variants


def similarity(first, second, language):

    first_variants = numeric_variants(
        first, language
    )

    second_variants = numeric_variants(
        second, language
    )

    return max(
        SequenceMatcher(
            None,
            a,
            b,
            autojunk=False
        ).ratio()
        for a in first_variants
        for b in second_variants
    )

def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def save_json(path, data):

    temp = path.with_suffix(".json.tmp")

    temp.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temp.replace(path)


# ==========================================
# ALINEACION MEDIANTE PROGRAMACION DINAMICA
# ==========================================

def align_words(script_words, recognized, language):

    n = len(script_words)
    m = len(recognized)

    source = [
        item["word"] for item in recognized
    ]

    dp = [
        [float("inf")] * (m + 1)
        for _ in range(n + 1)
    ]

    back = [
        [None] * (m + 1)
        for _ in range(n + 1)
    ]

    dp[0][0] = 0.0

    def update(i, j, ni, nj, cost):

        total = dp[i][j] + cost

        if total < dp[ni][nj]:

            dp[ni][nj] = total
            back[ni][nj] = (i, j)

    for i in range(n + 1):

        for j in range(m + 1):

            if dp[i][j] == float("inf"):
                continue

            # Palabra del guion no reconocida.
            if i < n:

                update(
                    i, j,
                    i + 1, j,
                    GAP_COST
                )

            # Palabra adicional de Whisper.
            if j < m:

                update(
                    i, j,
                    i, j + 1,
                    GAP_COST
                )

            # Comparar palabras y grupos.
            for a in range(
                1, min(MAX_GROUP, n - i) + 1
            ):

                for b in range(
                    1, min(MAX_GROUP, m - j) + 1
                ):

                    # Evitar agrupaciones innecesarias.
                    if a > 1 and b > 1:
                        continue

                    expected = " ".join(
                        script_words[i:i + a]
                    )

                    detected = " ".join(
                        source[j:j + b]
                    )

                    score = similarity(
                        expected,
                        detected,
                        language
                    )

                    # Exigir mayor similitud para unir
                    # o dividir grupos de palabras.
                    if (a > 1 or b > 1) and score < 0.90:
                        continue

                    cost = (
                        (1.0 - score)
                        + 0.25 * (a + b - 2)
                    )

                    update(
                        i, j,
                        i + a, j + b,
                        cost
                    )

    # Reconstruir el camino de menor costo.
    operations = []

    i, j = n, m

    while i > 0 or j > 0:

        previous = back[i][j]

        if previous is None:

            raise RuntimeError(
                "No se pudo reconstruir la alineacion."
            )

        pi, pj = previous

        operations.append({
            "script": script_words[pi:i],
            "recognized": recognized[pj:j]
        })

        i, j = pi, pj

    operations.reverse()

    return operations


# ==========================================
# DISTRIBUIR TIMESTAMPS
# ==========================================

def distribute_words(words, start, end):

    weights = [
        max(1, len(normalize(word)))
        for word in words
    ]

    total_weight = sum(weights)

    duration = max(0, end - start)

    result = []
    accumulated = 0

    for index, word in enumerate(words):

        word_start = (
            start
            + duration * accumulated / total_weight
        )

        accumulated += weights[index]

        word_end = (
            start
            + duration * accumulated / total_weight
        )

        result.append({
            "word": word,
            "start": round(word_start, 3),
            "end": round(word_end, 3)
        })

    return result


# ==========================================
# CONSTRUIR PALABRAS ALINEADAS
# ==========================================

def build_alignment(operations, language):

    aligned = []
    changes = []
    warnings = []

    for index, operation in enumerate(operations):

        expected = operation["script"]
        detected = operation["recognized"]

        original_text = " ".join(
            item["word"] for item in detected
        )

        expected_text = " ".join(expected)

        # Texto adicional de Whisper.
        if not expected:

            changes.append({
                "type": "extra_transcription",
                "original": original_text,
                "corrected": "",
                "start": detected[0]["start"],
                "end": detected[-1]["end"]
            })

            warnings.append(
                f"Texto adicional: {original_text}"
            )

            continue

        # Palabra del guion no reconocida.
        if not detected:

            previous_end = (
                aligned[-1]["end"]
                if aligned
                else 0.0
            )

            next_start = previous_end

            for future in operations[index + 1:]:

                if future["recognized"]:

                    next_start = future[
                        "recognized"
                    ][0]["start"]

                    break

            start = previous_end
            end = max(start, next_start)

            aligned.extend(
                distribute_words(
                    expected, start, end
                )
            )

            changes.append({
                "type": "missing_transcription",
                "original": "",
                "corrected": expected_text,
                "start": start,
                "end": end
            })

            warnings.append(
                f"Texto no reconocido: {expected_text}"
            )

            continue

        start = detected[0]["start"]
        end = detected[-1]["end"]

        score = similarity(
            expected_text,
            original_text,
            language
        )

        aligned.extend(
            distribute_words(
                expected,
                start,
                end
            )
        )

        if expected_text != original_text:

            if len(expected) < len(detected):

                operation_type = "merge"

            elif len(expected) > len(detected):

                operation_type = "split"

            else:

                operation_type = "replace"

            changes.append({
                "type": operation_type,
                "original": original_text,
                "corrected": expected_text,
                "similarity": round(score, 3),
                "start": start,
                "end": end
            })

            if score < 0.65:

                warnings.append(
                    f"Coincidencia baja: "
                    f"{original_text} -> {expected_text}"
                )

    return aligned, changes, warnings


# ==========================================
# REPARAR TIMESTAMPS INVALIDOS
# ==========================================

def repair_timestamps(words, duration):

    repairs = []

    for index, word in enumerate(words):

        start = max(
            0.0,
            min(word["start"], duration)
        )

        end = max(
            0.0,
            min(word["end"], duration)
        )

        previous_end = (
            words[index - 1]["end"]
            if index > 0
            else 0.0
        )

        next_start = (
            words[index + 1]["start"]
            if index + 1 < len(words)
            else duration
        )

        if end <= start:

            original_start = start
            original_end = end

            estimated = min(
                0.35,
                max(
                    0.12,
                    len(word["word"]) * 0.04
                )
            )

            # Intentar recuperar tiempo anterior.
            start = max(
                previous_end,
                end - estimated
            )

            # Si no hay espacio, utilizar tiempo posterior.
            if end <= start:

                end = min(
                    duration,
                    next_start,
                    start + estimated
                )

            repairs.append({
                "word": word["word"],
                "original_start": original_start,
                "original_end": original_end,
                "start": round(start, 3),
                "end": round(end, 3),
                "resolved": end > start
            })

        word["start"] = round(start, 3)
        word["end"] = round(end, 3)

    return repairs


# ==========================================
# RECONSTRUIR SEGMENTOS
# ==========================================

def build_segments(words):

    segments = []
    current = []

    for word in words:

        current.append(word)

        if word["word"].endswith(
            (".", "!", "?")
        ):

            segments.append({
                "start": current[0]["start"],
                "end": current[-1]["end"],
                "text": " ".join(
                    item["word"]
                    for item in current
                )
            })

            current = []

    if current:

        segments.append({
            "start": current[0]["start"],
            "end": current[-1]["end"],
            "text": " ".join(
                item["word"]
                for item in current
            )
        })

    return segments


# ==========================================
# PROCESAR EPISODIO
# ==========================================

def align_episode(episode, language, force):

    episode_dir = (
        EPISODES / episode / language
    )

    script_path = episode_dir / "script.txt"
    timestamps_path = episode_dir / "timestamps.json"

    output = (
        episode_dir / "aligned_timestamps.json"
    )

    report_path = (
        episode_dir / "alignment_report.json"
    )

    for path in [script_path, timestamps_path]:

        if not path.is_file():

            raise FileNotFoundError(path)

    if (
        output.exists()
        and report_path.exists()
        and not force
    ):

        print(f"\nLa alineacion ya existe: {output}")
        print("Usa --force para regenerarla.")

        return

    started = time.perf_counter()

    print("\n" + "=" * 55)
    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print("=" * 55)

    script = script_path.read_text(
        encoding="utf-8-sig"
    )

    script_words = script.split()

    data = load_json(timestamps_path)

    recognized = [
        item.copy()
        for item in data["words"]
        if item["word"].strip()
    ]

    duration = float(data["duration"])

    if not script_words or not recognized:

        raise ValueError(
            "Guion o transcripcion vacios."
        )

    if duration <= 0:

        raise ValueError(
            "Duracion de audio invalida."
        )

    print(f"Palabras del guion: {len(script_words)}")
    print(f"Palabras de Whisper: {len(recognized)}")
    print("\nAlineando palabras...")

    operations = align_words(
        script_words,
        recognized,
        language
    )

    aligned, changes, warnings = build_alignment(
        operations,
        language
    )

    repairs = repair_timestamps(
        aligned,
        duration
    )

    # Comprobar que se conserve todo el guion.
    if [item["word"] for item in aligned] != script_words:

        raise RuntimeError(
            "La alineacion no conserva el guion completo."
        )

    for repair in repairs:

        if not repair["resolved"]:

            warnings.append(
                "Timestamp sin resolver: "
                + repair["word"]
            )

    result = {
        "language": language,
        "duration": duration,
        "segments": build_segments(aligned),
        "words": aligned
    }

    report = {
        "episode": episode,
        "language": language,
        "script_words": len(script_words),
        "recognized_words": len(recognized),
        "aligned_words": len(aligned),
        "changes": changes,
        "timestamp_repairs": repairs,
        "warnings": warnings
    }

    save_json(output, result)
    save_json(report_path, report)

    elapsed = time.perf_counter() - started

    print("\nAlineacion generada correctamente.")
    print(f"Palabras alineadas: {len(aligned)}")
    print(f"Correcciones: {len(changes)}")
    print(f"Timestamps reparados: {len(repairs)}")
    print(f"Advertencias: {len(warnings)}")
    print(f"Tiempo: {elapsed:.2f} s")

    if warnings:

        print("\nADVERTENCIAS:")

        for warning in warnings:

            print(f" - {warning}")

    print(f"\nArchivo: {output}")
    print(f"Reporte: {report_path}")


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

        align_episode(
            episode=args.episode,
            language=language,
            force=args.force
        )

    print("\nProceso de alineacion finalizado.")


if __name__ == "__main__":
    main()
