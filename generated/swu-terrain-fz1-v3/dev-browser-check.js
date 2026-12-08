const page = await browser.getPage('terrain-fz1-preview');
await page.goto('http://localhost:5173/@fs/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated/swu-terrain-fz1-v3/preview.html');
await page.waitForSelector('main h1', { timeout: 10000 });
console.log((await page.snapshot({ interactive: true, track: 'terrain-pilot', maxChars: 6000 })).full);
await page.waitForFunction(() => [...document.querySelectorAll('img')].every((image) => image.complete && image.naturalWidth > 0), { timeout: 10000 });
const report = await page.evaluate(() => {
  const buttons = [...document.querySelectorAll('section button')];
  const images = [...document.querySelectorAll('img')];
  return {
    url: location.href,
    expectedFields: Number(document.querySelector('h1').getAttribute('data-job-count')) * 2,
    fields: buttons.map((button) => ({ label: button.getAttribute('aria-label'),
      width: button.getBoundingClientRect().width, height: button.getBoundingClientRect().height,
      images: [...button.querySelectorAll('img')].map((image) => ({ src: image.getAttribute('src'), width: image.naturalWidth, height: image.naturalHeight })) })),
    imageCount: images.length,
    allImagesLoaded: images.every((image) => image.complete && image.naturalWidth > 0),
    groundShadows: document.querySelectorAll('[data-testid="building-ground-shadow"]').length,
  };
});
if (report.fields.length !== report.expectedFields || report.fields.some((field) => field.width !== 64 || field.height !== 64)) throw new Error('FieldCell size/count mismatch: ' + JSON.stringify(report));
if (report.groundShadows !== 4) throw new Error('Only the two ground settlements in both time states should retain their ground shadow: ' + report.groundShadows);
await page.screenshot({ path: '/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated/swu-terrain-fz1-v3/browser-pilot.png', fullPage: true });
console.log(JSON.stringify({ report, reportPath: saveFile('terrain-browser-pilot.json', JSON.stringify(report, null, 2)) }));
