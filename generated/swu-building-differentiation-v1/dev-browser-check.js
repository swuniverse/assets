const page = await browser.getPage('building-differentiation');
const root = '/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated';
const base =
  'http://localhost:5173/@fs' + root + '/swu-terrain-fz1-v3/preview.html';
const origin = new URL(base).origin;
const version =
  typeof buildingArtVersion === 'undefined' ? null : buildingArtVersion;
await page.goto(origin);
const manifest = await page.evaluate(async () => {
  const response = await fetch(
    '/assets/generated/swu-building-differentiation-v1/exports.json',
  );
  if (!response.ok)
    throw Error('Cannot read the active building graphics manifest');
  return await response.json();
});
const ids = manifest
  .filter(
    ({ id, prefix }) => !version || prefix?.startsWith(`${id}-${version}`),
  )
  .map(({ id }) => id);
if (!ids.length) throw Error('No matching building graphics to verify');
for (let offset = 0; offset < ids.length; offset += 15) {
  const batch = ids.slice(offset, offset + 15);
  const jobs = [
    ...new Set([
      ...batch,
      '13010300-default',
      '11010300-default',
      '85120300-default',
    ]),
  ];
  for (const state of [
    'normal',
    'construction',
    'inactive',
    'damaged',
    'admin',
  ]) {
    await page.goto(base + '?jobs=' + jobs.join(',') + '&scenario=' + state);
    await page.waitForSelector('section[data-job]');
    await page.waitForFunction(() =>
      [...document.images].every((img) => img.complete && img.naturalWidth > 0),
    );
    const result = await page.evaluate(() =>
      [...document.querySelectorAll('section[data-job]')].map((section) => ({
        id: section.getAttribute('data-job'),
        sources: [...section.querySelectorAll('img')].map((img) =>
          img.getAttribute('src'),
        ),
      })),
    );
    if (
      result.length !== jobs.length ||
      new Set(result.map(({ id }) => id)).size !== jobs.length
    )
      throw Error(JSON.stringify(result));
    for (const { id, sources } of result.filter((item) =>
      batch.includes(item.id),
    )) {
      for (const suffix of ['tag', 'nacht']) {
        const expected =
          '/assets/generated/swu-building-differentiation-v1/sprites/' +
          (manifest.find((item) => item.id === id).prefix ?? id) +
          '-' +
          suffix +
          '.png';
        if (!sources.includes(expected))
          throw Error(JSON.stringify({ state, id, expected, sources }));
      }
    }
    if (state === 'normal')
      await page.screenshot({
        path:
          root +
          '/swu-building-differentiation-v1/fieldcell-' +
          (version ?? 'audit') +
          '-' +
          (offset / 15 + 1) +
          '.png',
        fullPage: true,
      });
    console.log(state, result.length);
  }
}
const neighbourFamilies =
  version === 'v2'
    ? [7201, 7301, 7401, 1201, 1202, 8111, 8112, 8113]
    : version === 'press-v2'
      ? [6317, 8183, 8283]
      : [];
const neighbours =
  version === 'review-v2'
    ? [
        ...ids,
        '81810100-default',
        '81810100-deepwater',
        '33040300-water',
        '11010100-default',
        '13010100-default',
        '72010300-default',
      ]
    : neighbourFamilies.flatMap((family) =>
        ['0100', '0300'].map((faction) => family + faction + '-default'),
      );
if (neighbours.length) {
  await page.goto(base + '?jobs=' + neighbours.join(',') + '&scenario=normal');
  await page.waitForSelector('section[data-job]');
  await page.waitForFunction(() =>
    [...document.images].every((img) => img.complete && img.naturalWidth > 0),
  );
  const count = await page.evaluate(
    () => document.querySelectorAll('section[data-job]').length,
  );
  if (count !== neighbours.length)
    throw Error('Incomplete neighbouring building comparison');
  await page.screenshot({
    path:
      root +
      '/swu-building-differentiation-v1/fieldcell-' +
      version +
      '-neighbours.png',
    fullPage: true,
  });
  console.log('neighbours', count);
}
