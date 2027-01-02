
import json
import math
import time
import argparse

import numpy as np
import soundfile as sf

from pathlib import Path


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"


# ==========================================
# CONFIGURACION ACUSTICA
# ==========================================

WINDOW_MS = 10

MIN_SILENCE = 0.120
MIN_CORRECTION = 0.080
MIN_WORD_DURATION = 0.060

SAFETY_MARGIN = 0.030

MAX_SILENCE_DB = -45.0
RELATIVE_THRESHOLD_DB = 30.0

MIN_ACTIVE_DURATION = 0.040
EDGE_TOLERANCE = 0.060
SENTENCE_EDGE_TOLERANCE = 0.500
SENTENCE_MIN_SILENCE = 0.250
SENTENCE_MIN_SILENCE_RATIO = 0.40


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def save_json(path, data):

    temporary = path.with_suffix(".json.tmp")

    temporary.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temporary.replace(path)


# ==========================================
# ANALIZAR ENERGIA DEL AUDIO
# ==========================================

def analyze_audio(path):

    audio, sample_rate = sf.read(
        str(path),
        dtype="float32",
        always_2d=True
    )

    if len(audio) == 0:

        raise ValueError("Audio vacio.")

    if not np.all(np.isfinite(audio)):

        raise ValueError(
            "El audio contiene valores invalidos."
        )

    duration = len(audio) / sample_rate

    window_size = max(
        1,
        round(sample_rate * WINDOW_MS / 1000)
    )

    window_duration = (
        window_size / sample_rate
    )

    levels = []

    for start in range(
        0,
        len(audio),
        window_size
    ):

        chunk = audio[
            start:start + window_size
        ]

        rms = np.sqrt(
            np.mean(
                np.square(chunk),
                dtype=np.float64
            )
        )

        db = 20 * np.log10(
            max(float(rms), 1e-8)
        )

        levels.append(db)

    levels = np.asarray(levels)

    reference_level = float(
        np.percentile(levels, 90)
    )

    if reference_level < -60:

        raise ValueError(
            "El audio presenta muy poca actividad."
        )

    threshold = min(
        MAX_SILENCE_DB,
        reference_level - RELATIVE_THRESHOLD_DB
    )

    active = levels > threshold

    return {
        "duration": duration,
        "sample_rate": sample_rate,
        "window_duration": window_duration,
        "reference_level": reference_level,
        "threshold": threshold,
        "active": active
    }


# ==========================================
# DETECTAR INTERVALOS DE SILENCIO
# ==========================================

def detect_silences(analysis):

    active = analysis["active"]

    window_duration = (
        analysis["window_duration"]
    )

    duration = analysis["duration"]

    silences = []

    silence_start = None

    for index, is_active in enumerate(active):

        if not is_active:

            if silence_start is None:

                silence_start = index

        elif silence_start is not None:

            start = (
                silence_start * window_duration
            )

            end = index * window_duration

            if end - start >= MIN_SILENCE:

                silences.append({
                    "start": start,
                    "end": end
                })

            silence_start = None

    if silence_start is not None:

        start = (
            silence_start * window_duration
        )

        if duration - start >= MIN_SILENCE:

            silences.append({
                "start": start,
                "end": duration
            })

    return silences


# ==========================================
# MEDIR ACTIVIDAD EN UN INTERVALO
# ==========================================

def active_duration(
    analysis,
    start,
    end
):

    if end <= start:

        return 0.0

    window_duration = (
        analysis["window_duration"]
    )

    active = analysis["active"]

    first = max(
        0,
        math.floor(start / window_duration)
    )

    last = min(
        len(active),
        math.ceil(end / window_duration)
    )

    return float(
        np.count_nonzero(active[first:last])
        * window_duration
    )


# ==========================================
# REFINAR TIMESTAMPS DE PALABRAS
# ==========================================

def refine_words(
    words,
    analysis,
    silences
):

    refined = []
    corrections = []
    warnings = []

    duration = analysis["duration"]

    for index, word in enumerate(words):

        sentence_start = (
            index == 0
            or words[index - 1]["word"].endswith(
                (".", "!", "?")
            )
        )

        original_start = float(word["start"])
        original_end = float(word["end"])

        if (
            not math.isfinite(original_start)
            or not math.isfinite(original_end)
            or not 0 <= original_start < original_end
            or original_end > duration + 0.001
        ):

            raise ValueError(
                f"Timestamp invalido: {word}"
            )

        start = original_start
        end = min(original_end, duration)

        reasons = []
        word_duration = original_end - original_start

        for silence in silences:

            silence_start = silence["start"]
            silence_end = silence["end"]

            # Ignorar silencios que no coinciden
            # con el intervalo de la palabra.

            if (
                silence_end <= start
                or silence_start >= end
            ):

                continue
            
            silence_overlap = max(
                0.0,
                min(original_end, silence_end)
                - max(original_start, silence_start)
            )

            silence_ratio = (
                silence_overlap / word_duration
            )

            leading_tolerance = EDGE_TOLERANCE

            if (
                sentence_start
                and silence_overlap >= SENTENCE_MIN_SILENCE
                and silence_ratio >= SENTENCE_MIN_SILENCE_RATIO
            ):

                leading_tolerance = SENTENCE_EDGE_TOLERANCE

            # ==================================
            # CORREGIR INICIO
            # ==================================

            candidate_start = max(
                start,
                silence_end - SAFETY_MARGIN
            )

            leading_activity = active_duration(
                analysis,
                start,
                min(silence_start, end)
            )

            remaining_activity = active_duration(
                analysis,
                candidate_start,
                end
            )

            if (
                silence_start <= start + leading_tolerance
                and candidate_start - start >= MIN_CORRECTION
                and end - candidate_start >= MIN_WORD_DURATION
                and leading_activity <= leading_tolerance
                and remaining_activity >= MIN_ACTIVE_DURATION
            ):

                start = candidate_start

                reasons.append(
                    "sentence_leading_silence"
                    if leading_tolerance > EDGE_TOLERANCE
                    else "leading_silence"
                )

            # ==================================
            # CORREGIR FINAL
            # ==================================

            candidate_end = min(
                end,
                silence_start + SAFETY_MARGIN
            )

            trailing_activity = active_duration(
                analysis,
                max(silence_end, start),
                end
            )

            remaining_activity = active_duration(
                analysis,
                start,
                candidate_end
            )

            if (
                silence_end >= end - EDGE_TOLERANCE
                and end - candidate_end >= MIN_CORRECTION
                and candidate_end - start >= MIN_WORD_DURATION
                and trailing_activity <= EDGE_TOLERANCE
                and remaining_activity >= MIN_ACTIVE_DURATION
            ):

                end = candidate_end

                reasons.append(
                    "trailing_silence"
                )

        # ======================================
        # VALIDAR CORRECCION
        # ======================================

        start = round(start, 3)
        end = round(end, 3)

        if end <= start:

            start = original_start
            end = original_end

            reasons = []

            warnings.append({
                "word": word["word"],
                "reason": "invalid_correction",
                "start": original_start,
                "end": original_end
            })

        updated_word = {
            **word,
            "start": start,
            "end": end
        }

        refined.append(updated_word)

        if reasons:

            corrections.append({
                "word": word["word"],
                "original_start": original_start,
                "original_end": original_end,
                "start": start,
                "end": end,
                "start_shift": round(
                    start - original_start,
                    3
                ),
                "end_shift": round(
                    end - original_end,
                    3
                ),
                "reasons": reasons
            })

        # Advertir sobre palabras que contienen
        # silencios importantes no corregidos.

        for silence in silences:

            overlap = max(
                0,
                min(end, silence["end"])
                - max(start, silence["start"])
            )

            if overlap >= MIN_SILENCE:

                warnings.append({
                    "word": word["word"],
                    "reason": "remaining_silence",
                    "start": start,
                    "end": end,
                    "silence_duration": round(
                        overlap,
                        3
                    )
                })

    return refined, corrections, warnings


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

def refine_episode(
    episode,
    language,
    force
):

    started = time.perf_counter()

    language_dir = (
        EPISODES / episode / language
    )

    narration = (
        language_dir / "narration.wav"
    )

    timestamps = (
        language_dir / "aligned_timestamps.json"
    )

    output = (
        language_dir / "refined_timestamps.json"
    )

    report_path = (
        language_dir / "refinement_report.json"
    )

    dependencies = [
        narration,
        timestamps,
        Path(__file__).resolve()
    ]

    for path in dependencies:

        if not path.is_file():

            raise FileNotFoundError(path)

    if (
        timestamps.stat().st_mtime
        < narration.stat().st_mtime
    ):

        raise ValueError(
            "Los timestamps alineados estan "
            "desactualizados."
        )

    if (
        output.is_file()
        and report_path.is_file()
        and not force
    ):

        latest_input = max(
            path.stat().st_mtime
            for path in dependencies
        )

        if (
            output.stat().st_mtime >= latest_input
            and report_path.stat().st_mtime >= latest_input
            and output.stat().st_size > 0
            and report_path.stat().st_size > 0
        ):

            print(
                f"\nTimestamps refinados actualizados: "
                f"{output}"
            )

            return

    data = load_json(timestamps)

    words = data["words"]

    if not words:

        raise ValueError(
            "No hay palabras para procesar."
        )

    # ==========================================
    # ANALISIS ACUSTICO
    # ==========================================

    analysis = analyze_audio(narration)

    if abs(
        analysis["duration"] - data["duration"]
    ) > 0.05:

        raise ValueError(
            "La duracion del audio no coincide "
            "con los timestamps."
        )

    silences = detect_silences(analysis)

    print("\n" + "=" * 55)
    print("BEYOND THE BYTE - TIMESTAMP REFINEMENT")
    print("=" * 55)

    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")

    print(
        f'Duracion: {analysis["duration"]:.3f}s'
    )

    print(
        f'Frecuencia: {analysis["sample_rate"]} Hz'
    )

    print(f"Palabras: {len(words)}")

    print(
        f'Nivel de referencia: '
        f'{analysis["reference_level"]:.2f} dBFS'
    )

    print(
        f'Umbral de silencio: '
        f'{analysis["threshold"]:.2f} dBFS'
    )

    print(
        f"Silencios detectados: {len(silences)}"
    )

    # ==========================================
    # REFINAR PALABRAS
    # ==========================================

    refined, corrections, warnings = refine_words(
        words,
        analysis,
        silences
    )

    # Comprobar que no se modifico el contenido.

    if (
        [word["word"] for word in refined]
        != [word["word"] for word in words]
    ):

        raise RuntimeError(
            "El refinamiento modifico el texto."
        )

    # Comprobar que no se altero el orden.

    for index in range(1, len(refined)):

        if (
            refined[index]["start"]
            < refined[index - 1]["start"]
        ):

            raise RuntimeError(
                "El refinamiento altero "
                "el orden de las palabras."
            )

    # ==========================================
    # MOSTRAR CORRECCIONES
    # ==========================================

    print("\nCORRECCIONES")
    print("-" * 55)

    for correction in corrections:

        print(
            f'{correction["word"]:<18}'
            f'{correction["original_start"]:.3f}'
            f' - {correction["original_end"]:.3f}s'
            f' -> {correction["start"]:.3f}'
            f' - {correction["end"]:.3f}s'
        )

    if not corrections:

        print(
            "No se encontraron correcciones "
            "con suficiente evidencia acustica."
        )

    # ==========================================
    # GUARDAR RESULTADOS
    # ==========================================

    result = {
        **data,
        "segments": build_segments(refined),
        "words": refined
    }

    report = {
        "episode": episode,
        "language": language,
        "duration": analysis["duration"],
        "sample_rate": analysis["sample_rate"],
        "parameters": {
            "window_ms": WINDOW_MS,
            "min_silence": MIN_SILENCE,
            "min_correction": MIN_CORRECTION,
            "min_word_duration": MIN_WORD_DURATION,
            "safety_margin": SAFETY_MARGIN,
            "max_silence_db": MAX_SILENCE_DB,
            "relative_threshold_db": RELATIVE_THRESHOLD_DB,
            "min_active_duration": MIN_ACTIVE_DURATION,
            "edge_tolerance": EDGE_TOLERANCE,
            "sentence_edge_tolerance": SENTENCE_EDGE_TOLERANCE,
            "sentence_min_silence": SENTENCE_MIN_SILENCE,
            "sentence_min_silence_ratio": SENTENCE_MIN_SILENCE_RATIO
                    },
        "reference_level_db": round(
            analysis["reference_level"],
            3
        ),
        "silence_threshold_db": round(
            analysis["threshold"],
            3
        ),
        "total_words": len(words),
        "corrected_words": len(corrections),
        "silences": [
            {
                "start": round(silence["start"], 3),
                "end": round(silence["end"], 3),
                "duration": round(
                    silence["end"] - silence["start"],
                    3
                )
            }
            for silence in silences
        ],
        "corrections": corrections,
        "warnings": warnings
    }

    save_json(output, result)
    save_json(report_path, report)

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 55)
    print("REFINAMIENTO COMPLETADO")
    print("=" * 55)

    print(f"Idioma: {language}")
    print(f"Palabras originales: {len(words)}")
    print(f"Palabras refinadas: {len(refined)}")
    print(f"Correcciones: {len(corrections)}")
    print(f"Advertencias: {len(warnings)}")
    print(f"Tiempo: {elapsed:.3f}s")
    print(f"Archivo: {output}")
    print(f"Reporte: {report_path}")


# ==========================================
# ARGUMENTOS
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "episode",
        nargs="?",
        default="001_bluetooth"
    )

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

    started = time.perf_counter()

    for language in languages:

        refine_episode(
            episode=args.episode,
            language=language,
            force=args.force
        )

    elapsed = time.perf_counter() - started

    print("\n" + "=" * 55)
    print("PROCESO DE REFINAMIENTO FINALIZADO")
    print("=" * 55)

    print(f"Idiomas procesados: {len(languages)}")
    print(f"Tiempo total: {elapsed:.3f}s")


if __name__ == "__main__":
    main()
