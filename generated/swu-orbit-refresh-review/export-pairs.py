"""Export orbital day/night sheets with a shared crop and original visual size."""
from pathlib import Path
import json
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
STATES = ("tag", "nacht")


def magick(*args):
    return subprocess.check_output(["magick", *map(str, args)], text=True)


def bounds(path):
    return tuple(map(int, magick(
        path, "-alpha", "extract", "-threshold", "50%", "-trim",
        "-format", "%w %h %X %Y", "info:",
    ).split()))


def export(record):
    key = record["key"]
    sheet = ROOT / record["source"]
    assert magick(sheet, "-format", "%wx%h", "info:") == "1536x1024"
    output_dir = ROOT / "sprites"
    output_dir.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="orbit-export-") as directory:
        inputs = [Path(directory) / f"{state}.png" for state in STATES]
        for column, output in enumerate(inputs):
            source = ROOT / record["nightSource"] if column and record.get("nightSource") else sheet
            region = "768x1024+0+0" if source != sheet else f"768x1024+{column * 768}+0"
            magick(source, "-crop", region, "+repage",
                   "-alpha", "on", "-fuzz", "18%", "-transparent", "#ff00ff",
                   "-depth", "8", f"PNG32:{output}")
            subprocess.run([
                "python3", str(ROOT.parent / "swu-stage-ii-simple-v2" / "despill.py"),
                str(output),
            ], check=True)
        pair = [bounds(file) for file in inputs]
        # A sheet may place the unchanged night object a few pixels off-center.
        # Register by translation, without changing either state's proportions.
        day, night = pair
        shift_x = round(day[2] + day[0] / 2 - night[2] - night[0] / 2)
        shift_y = round(day[3] + day[1] / 2 - night[3] - night[1] / 2)
        assert abs(shift_x) < 77 and abs(shift_y) < 103, (key, shift_x, shift_y)
        registered = Path(directory) / "registered-night.png"
        magick("-size", "768x1024", "xc:none", inputs[1], "-geometry",
               f"{shift_x:+d}{shift_y:+d}", "-composite", f"PNG32:{registered}")
        inputs[1] = registered
        pair = [bounds(file) for file in inputs]
        left, top = min(b[2] for b in pair), min(b[3] for b in pair)
        right, bottom = max(b[2] + b[0] for b in pair), max(b[3] + b[1] for b in pair)
        assert left > 3 and top > 3 and right < 765 and bottom < 1021, (key, pair)
        old = bounds(ROOT / "before" / f"{key}-tag.png")
        target_size = min(244, max(old[:2]))
        for file, state in zip(inputs, STATES):
            target = output_dir / f"{key}-{state}.png"
            magick(file, "-crop", f"{right-left}x{bottom-top}+{left}+{top}",
                   "+repage", "-resize", f"{target_size}x{target_size}",
                   "-gravity", "center", "-background", "none", "-extent", "256x256",
                   "-depth", "8", f"PNG32:{target}")
            subprocess.run([
                "python3", str(ROOT.parent / "swu-stage-ii-simple-v2" / "despill.py"),
                str(target),
            ], check=True)
            master = ROOT / "masters" / f"{key}-{state}.png"
            master.parent.mkdir(exist_ok=True)
            magick(file, "-crop", f"{right-left}x{bottom-top}+{left}+{top}",
                   "+repage", "-resize", f"{target_size*2}x{target_size*2}",
                   "-gravity", "center", "-background", "none", "-extent", "512x512",
                   "-depth", "8", f"PNG32:{master}")
        alpha = [subprocess.check_output([
            "magick", str(output_dir / f"{key}-{state}.png"),
            "-alpha", "extract", "-threshold", "50%", "-depth", "8", "gray:-",
        ]) for state in STATES]
        intersection = sum(bool(a) and bool(b) for a, b in zip(*alpha))
        union = sum(bool(a) or bool(b) for a, b in zip(*alpha))
        return {"key": key, "sourceBounds": pair, "nightTranslation": [shift_x, shift_y],
                "targetExtent": target_size,
                "dayNightSilhouetteIoU": round(intersection / union, 4),
                "outputBounds": [bounds(output_dir / f"{key}-{state}.png") for state in STATES]}


if __name__ == "__main__":
    records = json.loads((ROOT / "generation.json").read_text())
    report = [export(record) for record in records]
    (ROOT / "export-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
