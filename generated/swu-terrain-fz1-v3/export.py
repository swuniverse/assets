"""Export one generated pair and record geometry checks before visual approval."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from relight import relight
from sheet_lines import clean_file

ROOT = Path(__file__).resolve().parent
STATES = ("tag", "nacht")


def magick(*args):
    return subprocess.check_output(["magick", *map(str, args)], text=True)


def bounds(file):
    return tuple(map(int, magick(file, "-alpha", "extract", "-threshold", "50%",
                               "-trim", "-format", "%w %h %X %Y", "info:").split()))


def export(identifier):
    metadata = json.loads((ROOT / "generation" / f"{identifier}.json").read_text())
    inventory_file = ROOT / "inventory.json"
    inventory = json.loads(inventory_file.read_text())
    job = next(item for item in inventory["jobs"] + inventory.get("compositionPreviews", []) if item["id"] == identifier)
    source = Path(metadata["images"][0]["file_path"])
    assert source.parent == ROOT, source
    assert magick(source, "-format", "%wx%h", "info:") == "1536x1024"
    reference = Path(metadata["reference"])
    correction_file = ROOT / "generation" / f"{identifier}-night.json"
    if correction_file.exists():
        correction = json.loads(correction_file.read_text())
        if correction.get("daySource") == source.name:
            metadata["nightSource"] = Path(correction["images"][0]["file_path"]).name
    with tempfile.TemporaryDirectory(prefix="terrain-pair-") as directory:
        temp = Path(directory)
        inputs = [temp / f"{state}.png" for state in STATES]
        cleanup = []
        for column, output in enumerate(inputs):
            night_source = metadata.get("nightSource") if column else None
            input_file = ROOT / night_source if night_source else source
            region = "768x1024+0+0" if night_source else f"768x1024+{column*768}+0"
            magick(input_file, "-crop", region, "+repage", "-alpha", "on",
                   "-fuzz", "15%", "-transparent", "#ff00ff", "-depth", "8", f"PNG32:{output}")
            subprocess.run(["python3", str(ROOT.parent / "swu-stage-ii-simple-v2" / "despill.py"), str(output)], check=True)
            cleanup.append(clean_file(output))
        day, night = [bounds(file) for file in inputs]
        for original_bounds in [day, night]:
            width, height, left, top = original_bounds
            assert left > 2 and top > 2 and left+width < 766 and top+height < 1022, (identifier, "clipped source before registration", original_bounds)
        shift_x = round(day[2] + day[0]/2 - night[2] - night[0]/2)
        shift_y = round(day[3] + day[1]/2 - night[3] - night[1]/2)
        assert abs(shift_x) < 120 and abs(shift_y) < 120, (identifier, shift_x, shift_y)
        registered = temp / "night-registered.png"
        magick("-size", "768x1024", "xc:none", inputs[1], "-geometry",
               f"{shift_x:+d}{shift_y:+d}", "-composite", f"PNG32:{registered}")
        inputs[1] = registered
        # Thin dock rails need registration by the whole silhouette, not by a
        # bounding box whose extremity can be one small antenna or status lamp.
        masks = [subprocess.check_output(["magick", str(file), "-alpha", "extract",
                 "-threshold", "50%", "-depth", "8", "gray:-"]) for file in inputs]
        day_bits, night_bits = [int.from_bytes(mask, "little") for mask in masks]
        canvas_mask = (1 << (768 * 1024 * 8)) - 1
        night_bounds = bounds(inputs[1])
        best = (-1, 0, 0)
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                if not (2 < night_bounds[2]+dx and night_bounds[2]+night_bounds[0]+dx < 766
                        and 2 < night_bounds[3]+dy and night_bounds[3]+night_bounds[1]+dy < 1022):
                    continue
                offset = (dx + dy*768)*8
                shifted = ((night_bits << offset) & canvas_mask) if offset >= 0 else night_bits >> -offset
                intersection = (day_bits & shifted).bit_count()
                union = (day_bits | shifted).bit_count()
                score = intersection/union if union else 0
                if score > best[0]: best = (score, dx, dy)
        if best[1] or best[2]:
            aligned = temp / "night-aligned.png"
            magick("-size", "768x1024", "xc:none", inputs[1], "-geometry",
                   f"{best[1]:+d}{best[2]:+d}", "-composite", f"PNG32:{aligned}")
            inputs[1] = aligned
            shift_x += best[1]
            shift_y += best[2]
        pair = [bounds(file) for file in inputs]
        left, top = min(b[2] for b in pair), min(b[3] for b in pair)
        right, bottom = max(b[2]+b[0] for b in pair), max(b[3]+b[1] for b in pair)
        assert left > 2 and top > 2 and right < 766 and bottom < 1022, (identifier, pair)
        original = bounds(reference)
        target_extent = min(244, max(original[:2]))
        crop = f"{right-left}x{bottom-top}+{left}+{top}"
        for file, state in zip(inputs, STATES):
            for dimension, folder in [(256, "sprites"), (512, "masters")]:
                target = ROOT / folder / f"{identifier}-{state}.png"
                target.parent.mkdir(exist_ok=True)
                size = target_extent * dimension // 256
                magick(file, "-crop", crop, "+repage", "-resize", f"{size}x{size}",
                       "-gravity", "center", "-background", "none", "-extent",
                       f"{dimension}x{dimension}", "-depth", "8", f"PNG32:{target}")
                subprocess.run(["python3", str(ROOT.parent / "swu-stage-ii-simple-v2" / "despill.py"), str(target)], check=True)
        lighting = {}
        for dimension, folder in [(256, "sprites"), (512, "masters")]:
            evidence = relight(ROOT / folder / f"{identifier}-tag.png", ROOT / folder / f"{identifier}-nacht.png", dimension)
            if dimension == 256: lighting = evidence
        alpha = [subprocess.check_output(["magick", str(ROOT / "sprites" / f"{identifier}-{state}.png"),
                 "-alpha", "extract", "-threshold", "50%", "-depth", "8", "gray:-"]) for state in STATES]
        intersection = sum(bool(a) and bool(b) for a,b in zip(*alpha))
        union = sum(bool(a) or bool(b) for a,b in zip(*alpha))
        iou = intersection / union
        output_bounds = [bounds(ROOT / "sprites" / f"{identifier}-{state}.png") for state in STATES]
        ratio = min(max(b[:2]) / max(original[:2]) for b in output_bounds)
        report = {"id": identifier, "source": source.name,
                  "nightInput": {"source": metadata.get("nightSource", source.name),
                                 "region": "768x1024+0+0" if metadata.get("nightSource") else "768x1024+768+0"},
                  "sourceBounds": pair,
                  "originalCellBounds": [day, night], "sheetLineCleanup": dict(zip(STATES, cleanup)),
                  "nightTranslation": [shift_x, shift_y], "targetExtent": target_extent,
                  "dayNightSilhouetteIoU": round(iou, 4), "originalSizeRatio": round(ratio, 4),
                  "outputBounds": output_bounds, "nightLighting": lighting}
        (ROOT / "verification").mkdir(exist_ok=True)
        (ROOT / "verification" / f"{identifier}.json").write_text(json.dumps(report, indent=2) + "\n")
        job["status"] = "exported" if iou >= .95 and lighting["rawNightSilhouetteIoU"] >= .90 and ratio >= .9 else "needs-night" if lighting["rawNightSilhouetteIoU"] < .90 else "needs-size"
        job["verification"] = f"verification/{identifier}.json"
        inventory_file.write_text(json.dumps(inventory, indent=2) + "\n")
        print(json.dumps({"id": identifier, "status": job["status"], "finalAlphaIoU": round(iou,4),
                          "sourceNightIoU256": round(lighting["rawNightSilhouetteIoU"],4),
                          "nightMethod": lighting["method"], "sizeRatio": round(ratio,4)}))


if __name__ == "__main__":
    export(sys.argv[1])
