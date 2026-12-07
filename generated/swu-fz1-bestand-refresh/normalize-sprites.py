"""Reframe both states together to the original FZ1 sprite's visual scale."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT.parent.parent
DESPILL = ROOT.parent / "swu-stage-ii-simple-v2" / "despill.py"
STATES = ("tag", "nacht")


def magick(*args):
    return subprocess.check_output(["magick", *map(str, args)], text=True)


def bounds(file):
    return tuple(map(int, magick(
        file, "-alpha", "extract", "-threshold", "50%", "-trim",
        "-format", "%w %h %X %Y", "info:",
    ).split()))


def source_for(key):
    record = json.loads((ROOT / f"{key}.json").read_text())
    return ROOT / record["images"][0]


def extract(file, region, output):
    magick(file, "-crop", region, "+repage", "-alpha", "on",
           "-fuzz", "23%", "-transparent", "#ff00ff",
           "-depth", "8", f"PNG32:{output}")


def normalize(item):
    key = item["ids"][0]
    targets = [ROOT / "sprites" / f"{key}-{state}.png" for state in STATES]
    with TemporaryDirectory(prefix="fz1-scale-") as directory:
        temp = Path(directory)
        inputs = [temp / f"{state}.png" for state in STATES]
        # These sprites extend beyond the regular contact-sheet cell crop.
        approved_regions = {
            11010100: "540x650+0+155",
            11010300: "518x650+540+155",
            81210100: "478x650+1058+155",
        }
        if key in approved_regions:
            sheets = [ROOT / "freigegebene-tagproben.png", source_for("freigegebene-nacht")]
            for sheet, output in zip(sheets, inputs):
                extract(sheet, approved_regions[key], output)
        elif key == 85010100:
            sheet = source_for("rebellen-werftkomplex-korrektur")
            for row, output in enumerate(inputs):
                extract(sheet, f"700x512+0+{row * 512}", output)
        else:
            for source, output in zip(targets, inputs):
                output.write_bytes(source.read_bytes())

        for file in inputs:
            subprocess.run(["python3", str(DESPILL), str(file)], check=True)
        pair = [bounds(file) for file in inputs]
        left, top = min(b[2] for b in pair), min(b[3] for b in pair)
        right = max(b[2] + b[0] for b in pair)
        bottom = max(b[3] + b[1] for b in pair)
        width, height = right - left, bottom - top
        original = bounds(ASSETS / "buildings" / item["source"])
        target_size = min(244, max(original[:2]))
        crop = f"{width}x{height}+{left}+{top}"
        for file, output in zip(inputs, targets):
            magick(file, "-crop", crop, "+repage", "-resize",
                   f"{target_size}x{target_size}", "-gravity", "center",
                   "-background", "none", "-extent", "256x256",
                   "-depth", "8", f"PNG32:{output}")
        return key, target_size


if __name__ == "__main__":
    inventory = json.loads((ROOT / "inventory.json").read_text())
    with ThreadPoolExecutor(max_workers=8) as pool:
        report = list(pool.map(normalize, inventory))
    print(f"Normalized {len(report)} day/night pairs")
