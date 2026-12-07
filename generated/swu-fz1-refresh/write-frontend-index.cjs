const { writeFileSync } = require('node:fs');
const { join } = require('node:path');
const inventory = require('./inventory.json');
const refreshed = new Map(
  require('../swu-fz1-bestand-refresh/inventory.json').map(({ source, ids }) => [
    source, ids[0],
  ]),
);

const entries = inventory
  .filter(({ source }) => !source.startsWith('ore/'))
  .map(({ source, ids, keepDay }) => {
    const refreshedSprite = refreshed.get(source);
    if (keepDay !== (refreshedSprite === ids[0])) {
      throw new Error(`Inconsistent FZ1 Bestand artwork: ${source}`);
    }
    const key = source.replace(/^generated\//, '');
    return [key, { sprite: String(ids[0]), ...(refreshedSprite ? { refreshed: true } : {}) }];
  })
  .sort(([a], [b]) => a.localeCompare(b));

const body = Object.fromEntries(entries);
const source = [
  '// Generated from the FZ1 artwork inventories.',
  'export const FZ1_BUILDING_ART: Readonly<',
  '  Record<string, { sprite: string; refreshed?: true } | undefined>',
  '> = ' + JSON.stringify(body, null, 2).replace(/"(sprite|refreshed)":/g, '$1:') + ';',
  '',
].join('\n');
writeFileSync(join(__dirname, '../../../apps/frontend/src/lib/fz1-building-art.ts'), source);
