"""Refresh export provenance without silently changing approved pixels."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "inventory.json"


def hashes(identifier):
    return {f"{folder}-{state}": hashlib.sha256(subprocess.check_output([
        "magick", str(ROOT / folder / f"{identifier}-{state}.png"), "-depth", "8", "rgba:-"])).hexdigest()
        for folder in ["sprites", "masters"] for state in ["tag", "nacht"]}


inventory = json.loads(FILE.read_text())
approved = [job["id"] for job in inventory["jobs"] + inventory.get("compositionPreviews", []) if job["status"] == "approved"]
if "--missing-source-evidence" in sys.argv:
    approved = [identifier for identifier in approved if "originalCellBounds" not in json.loads((ROOT / "verification" / f"{identifier}.json").read_text())]
results = []
for identifier in approved:
    before = hashes(identifier)
    subprocess.run(["python3", str(ROOT / "export.py"), identifier], check=True)
    after = hashes(identifier)
    inventory = json.loads(FILE.read_text())
    job = next(job for job in inventory["jobs"] + inventory.get("compositionPreviews", []) if job["id"] == identifier)
    unchanged = before == after
    if unchanged and job["status"] == "exported":
        job["status"] = "approved"
        if job.get("visualReview"):
            job["visualReview"]["fileHashes"] = {state: hashlib.sha256((ROOT / "sprites" / f"{identifier}-{state}.png").read_bytes()).hexdigest() for state in ["tag", "nacht"]}
        FILE.write_text(json.dumps(inventory, indent=2) + "\n")
    results.append({"id": identifier, "pixelsUnchanged": unchanged, "before": before, "after": after, "status": job["status"]})
(ROOT / "verification" / "approved-refresh.json").write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps({"refreshed": len(results), "pixelsUnchanged": all(result["pixelsUnchanged"] for result in results)}))
