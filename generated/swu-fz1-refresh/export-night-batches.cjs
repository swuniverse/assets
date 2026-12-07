const { execFileSync } = require('node:child_process');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const inventory = require('./inventory.json');

const keys = process.argv.slice(2);
const assets = join(__dirname, '../..');
const files = [];
for (const key of keys) {
  const { images } = JSON.parse(readFileSync(join(__dirname, `${key}.json`), 'utf8'));
  const ids = JSON.parse(readFileSync(join(__dirname, `${key}-ids.json`), 'utf8'));
  const days = ids.map((id) => {
    const item = inventory.find(({ ids, keepDay }) => keepDay && ids[0] === id);
    if (!item) throw new Error(`No retained FZ1 day asset for ${id}`);
    return join(assets, 'buildings', item.source);
  });
  execFileSync('bash', [
    join(__dirname, 'export-existing-nights.sh'),
    join(__dirname, images[0]),
    ...days,
  ], { stdio: 'inherit' });
  ids.forEach((id, index) => files.push(days[index], join(__dirname, 'sprites', `${id}-nacht.png`)));
}
if (files.length) {
  execFileSync('magick', [
    'montage', ...files, '-thumbnail', '64x64',
    '-tile', '6x', '-geometry', '64x64+6+6', '-background', '#191a2d',
    join(__dirname, `${keys[0]}-bis-${keys.at(-1)}-64.png`),
  ], { stdio: 'inherit' });
}
