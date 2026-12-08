// Record a visual decision only after inspecting the named 64px gallery.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const root = __dirname;
const [relative, notes] = process.argv.slice(2);
if (!relative || !notes) throw new Error('Usage: approve-gallery.cjs gallery/manifest.json "visual findings"');
const manifestPath = path.resolve(root, relative);
if (!manifestPath.startsWith(root + path.sep)) throw new Error('Gallery must belong to this collection');
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
if (!fs.existsSync(path.join(root, manifest.gallery))) throw new Error('Missing gallery image');
const filename = path.join(root, 'inventory.json');
const inventory = JSON.parse(fs.readFileSync(filename, 'utf8'));
const jobs = [...inventory.jobs, ...(inventory.compositionPreviews ?? [])];
const approval = { gallery: manifest.gallery, manifest: relative, notes, reviewedAt: new Date().toISOString() };
const checked = [];
for (const id of manifest.jobs) {
  const job = jobs.find((item) => item.id === id);
  if (!job || !['exported', 'approved'].includes(job.status)) throw new Error('Unverified job: ' + id);
  const verification = JSON.parse(fs.readFileSync(path.join(root, job.verification), 'utf8'));
  if (verification.nightLighting.rawNightSilhouetteIoU < .90 || verification.originalSizeRatio < .90 || verification.dayNightSilhouetteIoU < .95) throw new Error('Failed geometry checks: ' + id);
  const hashes = {};
  for (const state of ['tag', 'nacht']) hashes[state] = crypto.createHash('sha256').update(fs.readFileSync(path.join(root, 'sprites', id + '-' + state + '.png'))).digest('hex');
  checked.push({ job, hashes });
}
for (const { job, hashes } of checked) {
  job.status = 'approved';
  job.visualReview = { ...approval, fileHashes: hashes };
}
fs.writeFileSync(filename, JSON.stringify(inventory, null, 2) + '\n');
console.log(JSON.stringify({ approved: checked.map(({job}) => job.id), gallery: manifest.gallery }));
