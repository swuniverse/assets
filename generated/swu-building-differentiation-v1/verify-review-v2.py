"""Verify the nine replacement pairs without changing the approved older assets."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
expected = {
    f'{key}-{environment}'
    for key, environments in (
        ('15010100', ('default', 'deepwater')),
        ('SEC1L', ('default', 'deepwater')),
        ('81990100', ('default', 'deepwater')),
        ('31020300', ('default', 'water', 'deepwater')),
    )
    for environment in environments
}
sources = json.loads((ROOT / 'review-v2-sources.json').read_text())
cells = [cell for source in sources for cell in source['cells'] if cell]
versions = {cell: source['version'] for source in sources for cell in source['cells'] if cell}
assert len(cells) == len(set(cells)) == 9 and set(cells) == expected
exports = {entry['id']: entry for entry in json.loads((ROOT / 'exports.json').read_text())}
checks = []
for cell in cells:
    entry = exports[cell]
    assert entry['prefix'] == f'{cell}-{versions[cell]}'
    for dimension, folder in ((256, 'sprites'), (512, 'masters')):
        alphas = []
        for state in ('tag', 'nacht'):
            path = ROOT / folder / f"{entry['prefix']}-{state}.png"
            size = subprocess.check_output(['magick', str(path), '-format', '%wx%h', 'info:']).decode()
            assert size == f'{dimension}x{dimension}', path
            if folder == 'sprites':
                assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'][path.name]
            rgba = subprocess.check_output(['magick', str(path), '-depth', '8', 'rgba:-'])
            alpha = rgba[3::4]
            assert min(alpha) == 0 and max(alpha) == 255
            assert not any(alpha[:dimension] + alpha[-dimension:] + alpha[::dimension] + alpha[dimension-1::dimension])
            assert not any(r > 210 and g < 40 and b > 210 and a > 240
                           for r, g, b, a in zip(rgba[::4], rgba[1::4], rgba[2::4], alpha)), path
            alphas.append(alpha)
        assert alphas[0] == alphas[1], cell
    checks.append({'id': cell, 'hashes': True, 'dimensions': True,
                   'transparentEdges': True, 'noOpaqueMagenta': True, 'dayNightAlphaIdentical': True})
(ROOT / 'review-v2-verification.json').write_text(json.dumps(checks, indent=2) + '\n')
print(f'Verified {len(checks)} pairs at 256px and 512px')
