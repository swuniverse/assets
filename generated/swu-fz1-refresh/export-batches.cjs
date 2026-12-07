const { execFileSync } = require('node:child_process');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');

for (const key of process.argv.slice(2)) {
  const { images, columns } = JSON.parse(readFileSync(join(__dirname, `${key}.json`), 'utf8'));
  const [day, night = day] = images.map((filename) => join(__dirname, filename));
  execFileSync('bash', [
    join(__dirname, 'export-pairs.sh'),
    day,
    night,
    ...columns.map(String),
  ], { stdio: 'inherit' });
}
