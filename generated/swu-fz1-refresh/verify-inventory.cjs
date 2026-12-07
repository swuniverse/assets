const { execFileSync } = require('node:child_process');
const { existsSync } = require('node:fs');
const { join, resolve } = require('node:path');
const directory = process.argv.slice(2).find((arg) => !arg.startsWith('--'));
const root = directory ? resolve(directory) : __dirname;
const inventory = require(join(root, 'inventory.json'));

const expected = new Set(
  inventory.flatMap(({ source, ids, keepDay }) => {
    const key = source.startsWith('ore/') ? source.slice(4) : ids[0];
    const night = `${key}-nacht.png`;
    return keepDay ? [night] : [`${key}-tag.png`, night];
  }),
);
const paths = [...expected].map((filename) => join(root, 'sprites', filename));
const present = paths.filter(existsSync);
const properties = present.length
  ? execFileSync('magick', ['identify', '-format', '%wx%h %[channels] %[opaque]\n', ...present], {
      encoding: 'utf8',
    }).trim().split('\n')
  : [];
const invalid = present.filter((_, index) => !/^256x256 \S*a(?: \S+)? False$/i.test(properties[index]));
const missing = paths.filter((path) => !existsSync(path));
console.log(JSON.stringify({ expected: expected.size, present: present.length, missing: missing.length, invalid }, null, 2));
if (invalid.length || (process.argv.includes('--complete') && missing.length)) process.exitCode = 1;
