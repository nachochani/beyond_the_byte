
import argparse
import json
import time
import unicodedata

from pathlib import Path


ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"


# ==========================================
# UTILIDADES
# ==========================================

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


def normalize(text):

    text = unicodedata.normalize(
        "NFKD",
        text.casefold()
    )

    return "".join(
        char for char in text
        if char.isalnum()
    )


# ==========================================
# BUSCAR FRASES EN LA NARRACION
# ==========================================

def find_trigger(words, phrase, after_index):

    target = [
        normalize(word)
        for word in phrase.split()
    ]

    if not target or not all(target):

        raise ValueError(
            f"Frase de activacion invalida: {phrase}"
        )

    normalized = [
        normalize(item["word"])
        for item in words
    ]

    length = len(target)
    matches = []

    for index in range(
        after_index,
        len(normalized) - length + 1
    ):

        candidate = normalized[
            index:index + length
        ]

        if candidate == target:

            matches.append(index)

    if not matches:

        raise ValueError(
            f"No se encontro la frase: {phrase}"
        )

    if len(matches) > 1:

        raise ValueError(
            f"Frase ambigua: {phrase}. "
            f"Coincidencias: {len(matches)}. "
            "Utiliza una frase mas especifica."
        )

    index = matches[0]

    return {
        "start": float(words[index]["start"]),
        "word_index": index,
        "next_index": index + length
    }


# ==========================================
# GENERAR LINEA DE TIEMPO
# ==========================================

def generate_timeline(episode, language, force):

    episode_dir = EPISODES / episode
    language_dir = episode_dir / language

    storyboard_path = (
        episode_dir / "storyboard.json"
    )

    timestamps_path = (
        language_dir / "aligned_timestamps.json"
    )

    output = language_dir / "timeline.json"

    for path in [
        storyboard_path,
        timestamps_path
    ]:

        if not path.is_file():

            raise FileNotFoundError(path)

    if output.exists() and not force:

        print(f"\nLa timeline ya existe: {output}")
        print("Usa --force para regenerarla.")

        return

    started = time.perf_counter()

    storyboard = load_json(storyboard_path)
    timestamps = load_json(timestamps_path)

    words = timestamps["words"]
    duration = float(timestamps["duration"])

    scene_definitions = storyboard["scenes"]

    if not words or not scene_definitions:

        raise ValueError(
            "No hay palabras o escenas disponibles."
        )

    if duration <= 0:

        raise ValueError(
            "Duracion de narracion invalida."
        )

    scenes = []
    used_ids = set()

    next_index = 0

    print("\n" + "=" * 55)
    print(f"Episodio: {episode}")
    print(f"Idioma: {language}")
    print("=" * 55)

    for index, definition in enumerate(
        scene_definitions
    ):

        scene_id = definition["id"]

        if scene_id in used_ids:

            raise ValueError(
                f"ID de escena duplicado: {scene_id}"
            )

        used_ids.add(scene_id)

        if index == 0:

            start = float(definition["start"])
            trigger = None

            if start != 0:

                raise ValueError(
                    "La primera escena debe comenzar en 0."
                )

        else:

            trigger = definition["trigger"][language]

            match = find_trigger(
                words,
                trigger,
                next_index
            )

            start = match["start"]

            next_index = match["next_index"]

        if scenes and start <= scenes[-1]["start"]:

            raise ValueError(
                f"Orden temporal invalido: {scene_id}"
            )

        if not 0 <= start < duration:

            raise ValueError(
                f"Inicio fuera del audio: {scene_id}"
            )

        scenes.append({
            "id": scene_id,
            "file": definition["file"],
            "trigger": trigger,
            "start": round(start, 3)
        })

    # Calcular fin y duracion de cada escena.
    for index, scene in enumerate(scenes):

        end = (
            scenes[index + 1]["start"]
            if index + 1 < len(scenes)
            else duration
        )

        scene["end"] = round(end, 3)

        scene["duration"] = round(
            end - scene["start"],
            3
        )

        print(
            f'{scene["id"]:15} '
            f'{scene["start"]:6.2f} - '
            f'{scene["end"]:6.2f} s '
            f'({scene["duration"]:.2f} s)'
        )

    result = {
        "episode": episode,
        "language": language,
        "duration": duration,
        "scenes": scenes
    }

    save_json(output, result)

    elapsed = time.perf_counter() - started

    print("\nTimeline generada correctamente.")
    print(f"Escenas: {len(scenes)}")
    print(f"Duracion total: {duration:.2f} s")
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

        generate_timeline(
            episode=args.episode,
            language=language,
            force=args.force
        )

    print("\nProceso de timeline finalizado.")


if __name__ == "__main__":
    main()
