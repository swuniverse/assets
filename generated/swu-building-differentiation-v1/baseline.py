"""Render existing FZ1 sprites at the colony grid size."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
TERRAIN = ROOT.parent / "swu-terrain-fz1-v3"
KEYS = (
    "11010100 11010300 13010100 13010300 72010100 72010300 73010100 73010300 "
    "81120100 81120300 12020100 12020300 81010100 81010300 82810100 82810300 "
    "82820100 82820300 82830100 82830300"
).split()

families = {item["key"]: item for item in json.loads(
    (TERRAIN / "inventory.json").read_text()
)["families"]}
args = ["magick", "montage", "-font", "/System/Library/Fonts/Menlo.ttc",
        "-pointsize", "10", "-background", "#18202b", "-fill", "white"]
for key in KEYS:
    for state in ("tag", "nacht"):
        sprite = TERRAIN / "sprites" / f"{key}-default-{state}.png"
        if not sprite.exists():
            reference = families[key]["reference"].replace("-tag.png", f"-{state}.png")
            sprite = ROOT.parent.parent / reference
        assert sprite.exists(), sprite
        args += ["-label", f"{key} {state}", str(sprite)]
subprocess.run(args + ["-tile", "8x", "-geometry", "64x64+6+6",
                       str(ROOT / "baseline-64.png")], check=True)
