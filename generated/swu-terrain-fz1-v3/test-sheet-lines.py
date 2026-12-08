import subprocess
import tempfile
import unittest
from pathlib import Path
from sheet_lines import clean_pixels

ROOT = Path(__file__).resolve().parent


class SheetLines(unittest.TestCase):
    def test_actual_white_divider_preserves_every_non_line_pixel(self):
        source = ROOT / "edit-20261208-011213-ef2515-24020100-deepwater.png"
        with tempfile.TemporaryDirectory() as directory:
            for column in [0, 1]:
                file = Path(directory) / "keyed.png"
                subprocess.run(["magick", str(source), "-crop", f"768x1024+{768*column}+0", "+repage", "-alpha", "on", "-fuzz", "15%", "-transparent", "#ff00ff", "-depth", "8", f"PNG32:{file}"], check=True)
                subprocess.run(["python3", str(ROOT.parent / "swu-stage-ii-simple-v2/despill.py"), str(file)], check=True)
                original = subprocess.check_output(["magick", str(file), "-depth", "8", "rgba:-"])
                result, evidence = clean_pixels(original, 768, 1024)
                self.assertGreater(evidence["removedPixels"], 0)
                columns = set(evidence["columns"])
                for x in range(768):
                    for y in range(1024):
                        offset = (y*768+x)*4
                        if x not in columns:
                            self.assertEqual(result[offset:offset+4], original[offset:offset+4])

    def test_connected_clipped_hull_is_not_removed(self):
        source = bytearray(256*256*4)
        for y in range(256):
            for x in [254, 255]:
                source[(y*256+x)*4:(y*256+x)*4+4] = bytes([245,245,245,255])
        for y in range(100, 151):
            for x in range(230, 254):
                source[(y*256+x)*4:(y*256+x)*4+4] = bytes([245,245,245,255])
        result, evidence = clean_pixels(bytes(source), 256, 256)
        self.assertEqual(evidence["removedPixels"], 0)
        self.assertEqual(result, bytes(source))

    def test_actual_isolated_edge_pixel_preserves_the_farm(self):
        source = ROOT / "edit-20261208-010938-356339-23010300-deepwater.png"
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "keyed.png"
            subprocess.run(["magick", str(source), "-crop", "768x1024+768+0", "+repage", "-alpha", "on", "-fuzz", "15%", "-transparent", "#ff00ff", "-depth", "8", f"PNG32:{file}"], check=True)
            subprocess.run(["python3", str(ROOT.parent / "swu-stage-ii-simple-v2/despill.py"), str(file)], check=True)
            original = subprocess.check_output(["magick", str(file), "-depth", "8", "rgba:-"])
            result, evidence = clean_pixels(original, 768, 1024)
            self.assertEqual(evidence["removedPixels"], 1)
            self.assertEqual(len(evidence["singlePixels"]), 1)
            x,y = evidence["singlePixels"][0]
            offset = (y*768+x)*4
            self.assertEqual(result[:offset], original[:offset])
            self.assertEqual(result[offset+4:], original[offset+4:])


if __name__ == "__main__": unittest.main()
