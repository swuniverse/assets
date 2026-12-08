const page = await browser.getPage('building-differentiation');
const root = '/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated';
const base =
  'http://localhost:5173/@fs' + root + '/swu-terrain-fz1-v3/preview.html';
const origin = new URL(base).origin;
await page.goto(origin);
const ids = await page.evaluate(async () => {
  const response = await fetch(
    '/assets/generated/swu-building-differentiation-v1/exports.json',
  );
  if (!response.ok)
    throw Error('Cannot read the active building graphics manifest');
  return (await response.json()).map(({ id }) => id);
});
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
          id +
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
          '/swu-building-differentiation-v1/fieldcell-audit-' +
          (offset / 15 + 1) +
          '.png',
        fullPage: true,
      });
    console.log(state, result.length);
  }
}
