const page = await browser.getPage('building-differentiation');
const root = '/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated';
const base =
  'http://localhost:5173/@fs' + root + '/swu-terrain-fz1-v3/preview.html';
const keys = [
  '81120300',
  '12020300',
  '82810300',
  '82820300',
  '73010300',
  '72010100',
];
const ids = keys.flatMap((key) => [key + '-default', key + '-deepwater']);
for (const state of [
  'normal',
  'construction',
  'inactive',
  'damaged',
  'admin',
]) {
  await page.goto(
    base +
      '?jobs=' +
      [...ids, '13010300-default', '11010300-default', '85120300-default'].join(
        ',',
      ) +
      '&scenario=' +
      state,
  );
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
  if (result.length !== 15) throw Error(JSON.stringify(result));
  for (const { id, sources } of result.filter((item) =>
    ids.includes(item.id),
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
      path: root + '/swu-building-differentiation-v1/fieldcell-64.png',
      fullPage: true,
    });
  console.log(state, result.length);
}
