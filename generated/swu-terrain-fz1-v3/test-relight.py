import subprocess
import tempfile
import unittest
from pathlib import Path
from relight import relight


class Relighting(unittest.TestCase):
    def png(self, path, pixels):
        subprocess.run(["magick", "-size", "256x256", "-depth", "8", "rgba:-", str(path)],
                       input=pixels, check=True, capture_output=True)

    def test_source_guard_uses_unrounded_overlap(self):
        with tempfile.TemporaryDirectory() as directory:
            day, night = Path(directory)/"day.png", Path(directory)/"night.png"
            self.png(day, bytes([160,160,160,255])*25000 + bytes(4*(65536-25000)))
            self.png(night, bytes([80,80,100,255])*22499 + bytes(4*(65536-22499)))
            result = relight(day, night, 256)
            self.assertAlmostEqual(result["rawNightSilhouetteIoU"], .89996)
            self.assertLess(result["rawNightSilhouetteIoU"], .90)

    def test_night_cannot_add_geometry_or_light_outside_the_day(self):
        with tempfile.TemporaryDirectory() as directory:
            day, night = Path(directory)/"day.png", Path(directory)/"night.png"
            source = bytes([180,160,140,255])*10000 + bytes(4*(65536-10000))
            self.png(day, source)
            self.png(night, bytes([255,100,0,255])*12000 + bytes(4*(65536-12000)))
            result = relight(day, night, 256)
            rgba = subprocess.check_output(["magick", str(night), "-depth", "8", "rgba:-"])
            self.assertEqual(source[3::4], rgba[3::4])
            self.assertEqual(rgba[40000:], bytes(len(rgba)-40000))
            self.assertTrue(result["dayNightAlphaIdentical"])


if __name__ == "__main__": unittest.main()
