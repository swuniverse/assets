"""Show each generated pair at 64px on real land, water or deepwater terrain."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT.parent.parent
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"


def magick(*args):
    subprocess.run(["magick", *map(str, args)], check=True)


def terrain(job, state):
    if job["environment"] == "deepwater":
        return ASSETS / "generated/SWUfields/U401.png"
    if job["environment"] == "water":
        return ASSETS / "generated/SWUfields" / f"{'n' if state=='nacht' else 't'}C410.png"
    if job["key"].startswith("851"):
        return ASSETS / "generated/SWUfields/nOO10.png"
    return ASSETS / "generated/SWUfields" / f"{'n' if state=='nacht' else 't'}C119.png"


if __name__ == "__main__":
    inventory = json.loads((ROOT / "inventory.json").read_text())
    jobs = [job for job in inventory["jobs"] if job["status"] in ["exported", "needs-night", "needs-size", "approved"]]
    if "--pilot" in sys.argv: jobs = [job for job in jobs if job["pilot"]]
    if "--unreviewed" in sys.argv: jobs = [job for job in jobs if job["status"] != "approved"]
    if "--job" in sys.argv: jobs = [job for job in jobs if job["id"] == sys.argv[sys.argv.index("--job")+1]]
    label = sys.argv[sys.argv.index("--label")+1] if "--label" in sys.argv else datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    assert label.replace("-", "").isalnum(), "Invalid gallery label"
    gallery = ROOT / "gallery"
    gallery.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="terrain-gallery-") as directory:
        for page in range(0, len(jobs), 18):
            group = jobs[page:page+18]
            tiles = []
            for index, job in enumerate(group):
                filename = Path(directory) / f"{index}.png"
                args = ["-size", "420x165", "xc:#17232e", "-font", FONT, "-fill", "#e7edf3", "-pointsize", "12",
                        "-gravity", "NorthWest", "-annotate", "+8+8", f"{job['id']} {job['name'][:36]}"]
                old = ASSETS / job["reference"]
                args += ["(", old, "-resize", "64x64", ")", "-geometry", "+15+38", "-composite",
                         "-annotate", "+15+112", "Alt", "-annotate", "+105+112", "Neu Tag", "-annotate", "+195+112", "Neu Nacht"]
                for index, state in enumerate(["tag", "nacht"]):
                    x = 105+90*index
                    bg = terrain(job, state)
                    if not bg.exists(): bg = terrain(job, "nacht")
                    sprite = ROOT / "sprites" / f"{job['id']}-{state}.png"
                    args += ["(", bg, "-resize", "64x64!", "(", sprite, "-resize", "58x58", ")", "-gravity", "center", "-composite", ")",
                             "-gravity", "NorthWest", "-geometry", f"+{x}+38", "-composite"]
                report = json.loads((ROOT / job["verification"]).read_text())
                raw = report.get("nightLighting", {}).get("rawNightSilhouetteIoU", report["dayNightSilhouetteIoU"])
                args += ["-pointsize", "10", "-annotate", "+8+145", f"{job['status']} | Nachtkontur fixiert | Vorlage 256px {raw:.3f} | {job['environment']}", filename]
                magick(*args)
                tiles.append(filename)
            output = gallery / f"{'pilot' if '--pilot' in sys.argv else 'review'}-{label}-{page//18+1:03d}.png"
            magick("montage", *tiles, "-tile", "3x", "-geometry", "+3+3", "-background", "#0d141c", output)
            output.with_suffix(".json").write_text(json.dumps({"gallery": str(output.relative_to(ROOT)), "jobs": [job["id"] for job in group]}, indent=2) + "\n")
            print(output)
