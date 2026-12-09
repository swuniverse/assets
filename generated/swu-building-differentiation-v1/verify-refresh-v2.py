"""Check the versioned building matrix and render its 64px comparison."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
sources = json.loads((ROOT / "refresh-v2-sources.json").read_text())
exports = {item["id"]: item for item in json.loads((ROOT / "exports.json").read_text())}
expected = {f"{family}{faction}-{environment}"
            for family in (7201, 7301, 7401, 8113, 1202, 1101, 1301, 8121)
            for faction in ("0100", "0300") for environment in ("default", "deepwater")}
cells = [cell for source in sources for cell in source["cells"]]
assert len(cells) == len(set(cells)) == 32 and set(cells) == expected
assert {item["id"] for item in exports.values() if item.get("prefix") == f'{item["id"]}-v2'} == expected
args = ["magick", "montage", "-font", "/System/Library/Fonts/Menlo.ttc",
        "-pointsize", "9", "-background", "#18202b", "-fill", "white"]
checks = []
for id in cells:
    entry = exports[id]
    assert entry["prefix"] == f"{id}-v2"
    for dimension, folder in ((256, "sprites"), (512, "masters")):
        alphas = []
        for state in ("tag", "nacht"):
            image = ROOT / folder / f'{entry["prefix"]}-{state}.png'
            if dimension == 256:
                assert hashlib.sha256(image.read_bytes()).hexdigest() == entry["sha256"][image.name]
                args += ["-label", id, str(image)]
            size = subprocess.check_output(["magick", str(image), "-format", "%wx%h", "info:"]).decode()
            assert size == f"{dimension}x{dimension}", image
            rgba = subprocess.check_output(["magick", str(image), "-depth", "8", "rgba:-"])
            alpha = rgba[3::4]
            assert min(alpha) == 0 and max(alpha) == 255
            assert not any(alpha[:dimension] + alpha[-dimension:] + alpha[::dimension] + alpha[dimension-1::dimension])
            assert not any(r > 210 and g < 40 and b > 210 and a > 240
                           for r, g, b, a in zip(rgba[::4], rgba[1::4], rgba[2::4], alpha)), image
            if id.startswith("1301"):
                assert alpha[(dimension//2)*dimension + dimension//2] == 0, f"Filled settlement courtyard: {image}"
            alphas.append(alpha)
        assert alphas[0] == alphas[1], id
    checks.append({"id": id, "hashes": True, "dimensions": True,
                   "transparentEdges": True, "noOpaqueMagenta": True, "dayNightAlphaIdentical": True})
subprocess.run(args + ["-tile", "8x", "-geometry", "64x64+6+6",
                       str(ROOT / "refresh-v2-after-64.png")], check=True)
(ROOT / "refresh-v2-verification.json").write_text(json.dumps(checks, indent=2) + "\n")
print(f"Verified {len(checks)} pairs at 256px and 512px; 64px comparison saved")
