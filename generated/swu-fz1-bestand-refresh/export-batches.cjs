const { execFileSync } = require('node:child_process');
const { mkdtempSync, readFileSync, rmSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const exportPairs = join(__dirname, '../swu-fz1-refresh/export-pairs.sh');

for (const key of process.argv.slice(2)) {
  const { images, columns, reference } = JSON.parse(readFileSync(join(__dirname, `${key}.json`), 'utf8'));
  const [sheet] = images.map((filename) => join(__dirname, filename));
  const options = { env: { ...process.env, FZ1_SPRITE_DIR: join(__dirname, 'sprites') }, stdio: 'inherit' };
  if (key !== 'freigegebene-nacht') {
    execFileSync('bash', [exportPairs, sheet, sheet, ...columns.map(String)], options);
    continue;
  }

  const temporary = mkdtempSync(join(tmpdir(), 'fz1-approved-'));
  try {
    const day = join(temporary, 'day.png');
    const night = join(temporary, 'night.png');
    for (const [input, output] of [[join(__dirname, reference), day], [sheet, night]]) {
      execFileSync('magick', [input, '-crop', '1536x512+0+256', '+repage', output]);
    }
    execFileSync('bash', [exportPairs, day, night, ...columns.map(String)], options);
  } finally {
    rmSync(temporary, { recursive: true, force: true });
  }
}
