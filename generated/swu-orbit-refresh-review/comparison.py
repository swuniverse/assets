"""Build 64px comparisons and the complete orbit review without rescaling cells."""
from pathlib import Path
import json
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"


def magick(*args):
    subprocess.run(["magick", *map(str, args)], check=True)


def tile(item, output, corrected):
    key = str(item["id"])
    current = [ROOT / "sprites" / f"{key}-{state}.png" for state in ("tag", "nacht")]
    before = [ROOT / "before" / f"{key}-{state}.png" for state in ("tag", "nacht")]
    if not corrected:
        current = before
    images = before + current
    args = ["-size", "420x140", "xc:#17232e", "-font", FONT,
            "-fill", "#e7edf3", "-pointsize", "13", "-gravity", "NorthWest",
            "-annotate", "+10+7", f"{key} {item['name']}", "-pointsize", "11"]
    for index, (image, label) in enumerate(zip(images, ("Alt Tag", "Alt Nacht", "Neu Tag", "Neu Nacht"))):
        x = 13 + index * 102
        args += ["(", image, "-resize", "64x64", ")", "-geometry", f"+{x}+34",
                 "-composite", "-annotate", f"+{x}+106", label if corrected else label.replace("Neu", "Aktuell")]
    args += [output]
    magick(*args)


if __name__ == "__main__":
    items = json.loads((ROOT / "inventory-before.json").read_text())
    changed = {record["key"] for record in json.loads((ROOT / "generation.json").read_text())}
    with tempfile.TemporaryDirectory(prefix="orbit-comparison-") as directory:
        all_tiles, changed_tiles = [], []
        for item in sorted(items, key=lambda item: item["id"]):
            output = Path(directory) / f"{item['id']}.png"
            corrected = str(item["id"]) in changed
            tile(item, output, corrected)
            all_tiles.append(output)
            if corrected:
                changed_tiles.append(output)
        for tiles, filename in [(changed_tiles, "orbit-corrections-64.png"), (all_tiles, "orbit-all-64.png")]:
            magick("montage", *tiles, "-tile", "2x", "-geometry", "+4+4",
                   "-background", "#0d141c", ROOT / filename)
