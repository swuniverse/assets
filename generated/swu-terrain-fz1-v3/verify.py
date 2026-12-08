"""Check production coverage and image evidence before enabling the registry."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def pixels(file):
    return subprocess.check_output(["magick", str(file), "-depth", "8", "rgba:-"])


def verify(require_approved=True):
    inventory = json.loads((ROOT / "inventory.json").read_text())
    jobs = inventory["jobs"]
    assert len({job["id"] for job in jobs}) == len(jobs), "Duplicate production jobs"
    assert {job["key"] for job in jobs if job["environment"] == "deepwater"} == {family["key"] for family in inventory["families"]}
    assert not {job["id"] for job in jobs} & {job["id"] for job in inventory.get("compositionPreviews", [])}
    assert all(job.get("usage") == "composition-only" for job in inventory.get("compositionPreviews", []))
    results = []
    for job in jobs:
        if require_approved:
            assert job["status"] == "approved", (job["id"], job["status"])
            assert job.get("visualReview") and (ROOT / job["visualReview"]["gallery"]).is_file(), job["id"]
        elif job["status"] not in ["approved", "exported"]:
            continue
        generation = json.loads((ROOT / "generation" / f"{job['id']}.json").read_text())
        assert generation["model"] == "gpt-image-2", job["id"]
        assert generation["prompt"] and Path(generation["reference"]).is_file(), job["id"]
        source = Path(generation["images"][0]["file_path"])
        assert source.parent == ROOT and source.is_file(), source
        report = json.loads((ROOT / job["verification"]).read_text())
        assert report["source"] == source.name, (job["id"], "Export report uses a different source")
        if require_approved:
            assert report.get("sheetLineCleanup") and report.get("originalCellBounds"), job["id"]
            for width, height, left, top in report["originalCellBounds"]:
                assert left > 2 and top > 2 and left+width < 766 and top+height < 1022, (job["id"], "Clipped original source")
        assert report["nightLighting"]["rawNightSilhouetteIoU"] >= .90, job["id"]
        assert report["nightLighting"]["sourceMetricStage"] == "aligned-keyed-resized-256px-before-relighting", job["id"]
        assert report["originalSizeRatio"] >= .90, job["id"]
        assert report["nightInput"]["region"] in ["768x1024+0+0", "768x1024+768+0"], job["id"]
        assert (ROOT / report["nightInput"]["source"]).is_file(), job["id"]
        hashes = {}
        for dimension, folder in [(256, "sprites"), (512, "masters")]:
            pair = []
            for state in ["tag", "nacht"]:
                file = ROOT / folder / f"{job['id']}-{state}.png"
                if require_approved and folder == "sprites":
                    assert hashlib.sha256(file.read_bytes()).hexdigest() == job["visualReview"]["fileHashes"][state], (job["id"], "Changed since visual review")
                info = subprocess.check_output(["magick", "identify", "-format", "%wx%h %[channels]", str(file)], text=True)
                assert info.split()[:2] == [f"{dimension}x{dimension}", "srgba"], (file, info)
                rgba = pixels(file)
                assert len(rgba) == dimension * dimension * 4, file
                alpha = rgba[3::4]
                assert min(alpha) == 0 and max(alpha) == 255, file
                assert not any(alpha[:dimension] + alpha[-dimension:] + alpha[::dimension] + alpha[dimension-1::dimension]), file
                pair.append(alpha)
                hashes[f"{folder}-{state}"] = hashlib.sha256(rgba).hexdigest()
            assert pair[0] == pair[1], (job["id"], folder, "Night alpha changed")
        results.append({"id": job["id"], "pixelHashes": hashes, "sourceNightIoU256": report["nightLighting"]["rawNightSilhouetteIoU"]})
    output = {"complete": require_approved, "scope": inventory["scope"], "productionJobs": len(jobs), "checkedJobs": len(results), "jobs": results}
    (ROOT / "verification" / "collection.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "jobs"}))


if __name__ == "__main__":
    verify("--partial" not in sys.argv)
