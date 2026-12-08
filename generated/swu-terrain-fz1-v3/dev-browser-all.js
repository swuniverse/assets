const page = await browser.getPage('terrain-fz1-preview');
const base =
  'http://localhost:5173/@fs/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated/swu-terrain-fz1-v3/preview.html';
const directory =
  '/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated/swu-terrain-fz1-v3';
const reports = [];

async function check(query, screenshot) {
  await page.goto(base + '?' + query);
  await page.waitForSelector('main h1', { timeout: 10000 });
  await page.waitForFunction(
    () =>
      [...document.querySelectorAll('img')].every(
        (image) => image.complete && image.naturalWidth > 0,
      ),
    { timeout: 15000 },
  );
  const report = await page.evaluate(() => {
    const scenario =
      new URLSearchParams(location.search).get('scenario') ?? 'normal';
    const sections = [...document.querySelectorAll('section[data-job]')];
    return {
      url: location.href,
      scenario,
      jobCount: Number(
        document.querySelector('h1').getAttribute('data-job-count'),
      ),
      productionCount: Number(
        document.querySelector('h1').getAttribute('data-production-count'),
      ),
      jobs: sections.map((section) => ({
        id: section.getAttribute('data-job'),
        environment: section.getAttribute('data-environment'),
        fields: [...section.querySelectorAll('button')].map(
          (button, index) => ({
            width: button.getBoundingClientRect().width,
            height: button.getBoundingClientRect().height,
            label: button.getAttribute('aria-label'),
            sprites: [...button.querySelectorAll('img')]
              .filter((image) => image.src.includes('/sprites/'))
              .map((image) => ({
                src: image.getAttribute('src'),
                width: image.naturalWidth,
                height: image.naturalHeight,
                expected:
                  '/assets/generated/swu-terrain-fz1-v3/sprites/' +
                  section.getAttribute('data-job') +
                  (index === 0 ? '-tag.png' : '-nacht.png'),
              })),
            shadows: button.querySelectorAll(
              '[data-testid="building-ground-shadow"]',
            ).length,
            ghosts: button.querySelectorAll(
              '[data-testid="construction-ghost"]',
            ).length,
            reveals: button.querySelectorAll(
              '[data-testid="build-progress-reveal"]',
            ).length,
          }),
        ),
      })),
      allImagesLoaded: [...document.querySelectorAll('img')].every(
        (image) => image.complete && image.naturalWidth > 0,
      ),
    };
  });
  if (!report.allImagesLoaded || !report.jobs.length)
    throw new Error('Empty or broken preview: ' + query);
  for (const job of report.jobs) {
    if (job.fields.length !== 2)
      throw new Error('Missing day/night cells: ' + job.id);
    for (const field of job.fields) {
      if (field.width !== 64 || field.height !== 64)
        throw new Error('Wrong cell size: ' + job.id);
      const construction = report.scenario === 'construction';
      if (
        field.sprites.length !== (construction ? 2 : 1) ||
        field.sprites.some(
          (sprite) =>
            sprite.src !== sprite.expected ||
            sprite.width !== 256 ||
            sprite.height !== 256,
        )
      )
        throw new Error('Wrong artwork: ' + JSON.stringify({ job, field }));
      const shadows =
        job.environment === 'default' &&
        !job.id.startsWith('851') &&
        !construction
          ? 1
          : 0;
      if (
        field.shadows !== shadows ||
        field.ghosts !== Number(construction) ||
        field.reveals !== Number(construction)
      )
        throw new Error('Wrong field overlays: ' + job.id);
      if (
        report.scenario === 'inactive' &&
        !field.label.includes('deaktiviert')
      )
        throw new Error('Inactive state missing: ' + job.id);
      if (report.scenario === 'damaged' && !field.label.includes('beschädigt'))
        throw new Error('Damage state missing: ' + job.id);
      if (
        report.scenario === 'admin' &&
        !field.label.includes('Admin-Vorschau')
      )
        throw new Error('Admin state missing: ' + job.id);
    }
  }
  await page.screenshot({
    path: directory + '/browser/' + screenshot + '.png',
    fullPage: true,
  });
  reports.push(report);
  console.log(JSON.stringify({ checked: query, jobs: report.jobs.length }));
  return report;
}

const first = await check('mode=all&page=0', 'all-001');
if (first.jobCount !== first.productionCount)
  throw new Error('Production matrix is incomplete');
for (let index = 1; index < Math.ceil(first.jobCount / 18); index++)
  await check(
    'mode=all&page=' + index,
    'all-' + String(index + 1).padStart(3, '0'),
  );
const checkedIds = reports.flatMap((report) =>
  report.jobs.map((job) => job.id),
);
if (
  checkedIds.length !== first.jobCount ||
  new Set(checkedIds).size !== first.jobCount
)
  throw new Error('Incomplete page coverage');
await check('', 'pilot-normal');
for (const scenario of ['construction', 'inactive', 'damaged', 'admin'])
  await check('scenario=' + scenario, 'pilot-' + scenario);
console.log(
  JSON.stringify({
    complete: true,
    jobs: first.jobCount,
    pages: Math.ceil(first.jobCount / 18),
    reportPath: saveFile(
      'terrain-browser-all.json',
      JSON.stringify(reports, null, 2),
    ),
  }),
);
