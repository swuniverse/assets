"""Export reviewed contact-sheet cells and preserve their alpha at night."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
TERRAIN = ROOT.parent / "swu-terrain-fz1-v3"
sys.path.insert(0, str(TERRAIN))
from relight import relight

def magick(*args):
    return subprocess.check_output(["magick", *map(str, args)])

sources = json.loads((ROOT / "sources.json").read_text())
export_file = ROOT / "exports.json"
requested = set(sys.argv[1:])
assert requested <= {source["filename"] for source in sources if not source.get("archived")}
results = (
    {item["id"]: item for item in json.loads(export_file.read_text())}
    if requested and export_file.exists() else {}
)
for source in sources:
    if source.get("archived") or (requested and source["filename"] not in requested):
        continue
    sheet = ROOT / source["filename"]
    columns, rows = source.get("grid", [3, 2])
    assert magick(sheet, "-format", "%wx%h", "info:").decode() == f"{columns*512}x{rows*512}", sheet
    assert len(source["cells"]) <= columns * rows, sheet
    for cell, prefix in enumerate(source["cells"]):
        if prefix is None:
            continue
        for size, folder in [(512, "masters"), (256, "sprites")]:
            directory = ROOT / folder
            directory.mkdir(exist_ok=True)
            filename = f'{prefix}-{source["version"]}' if source.get("version") else prefix
            day = directory / f"{filename}-tag.png"
            night = directory / f"{filename}-nacht.png"
            region = (source["regions"][cell] if "regions" in source
                      else f"512x512+{cell%columns*512}+{cell//columns*512}")
            width, height = map(int, region.split("+")[0].split("x"))
            keyed = magick(sheet, "-crop", region, "+repage", "-alpha", "on",
                           "-fuzz", "15%", "-transparent", "#ff00ff",
                           "-depth", "8", "rgba:-")
            edge = [keyed[(y*width+x)*4+3] for y in range(height) for x in (0, width-1)]
            assert not any(edge + list(keyed[3:width*4:4]) + list(keyed[-width*4+3::4])), prefix
            magick(sheet, "-crop", region, "+repage", "-alpha", "on",
                   "-fuzz", "15%", "-transparent", "#ff00ff", "-trim", "+repage",
                   "-resize", f"{size*15//16}x{size*15//16}", "-gravity", "center",
                   "-background", "none", "-extent", f"{size}x{size}",
                   "-depth", "8", f"PNG32:{day}")
            subprocess.run([sys.executable, str(ROOT.parent / "swu-stage-ii-simple-v2/despill.py"),
                            str(day)], check=True)
            night.write_bytes(day.read_bytes())
            relight(day, night, size)
            alpha = [magick(p, "-depth", "8", "rgba:-")[3::4] for p in (day, night)]
            assert alpha[0] == alpha[1] and len(alpha[0]) == size**2 and min(alpha[0]) == 0 and max(alpha[0]) == 255, prefix
            if size == 256:
                results[prefix] = {"id": prefix, **({"prefix": filename} if filename != prefix else {}), "sha256": {
                    p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (day, night)
                }}
export_file.write_text(json.dumps(list(results.values()), indent=2) + "\n")
