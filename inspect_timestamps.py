
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

FILE = ROOT / "episodes" / "001_bluetooth" / "timestamps.json"

with open(FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

print("MARCAS DE TIEMPO\n")

for word in data["words"]:

    if word["start"] >= 16:
        break

    print(
        f'{word["start"]:6.2f} - '
        f'{word["end"]:6.2f} | '
        f'{word["word"]}'
    )
