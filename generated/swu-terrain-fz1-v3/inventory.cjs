const fs = require('node:fs');
const path = require('node:path');
const yaml = require('js-yaml');
const crypto = require('node:crypto');
const root = __dirname;
const filename = path.join(root, 'inventory.json');
const savedInventory = fs.existsSync(filename) ? JSON.parse(fs.readFileSync(filename, 'utf8')) : null;
const scopeIndex = process.argv.indexOf('--scope');
const scope = scopeIndex >= 0 ? process.argv[scopeIndex + 1] : savedInventory?.scope ?? 'current';
if (!['current', 'all'].includes(scope)) throw new Error('Scope must be current or all');
const workspace = path.resolve(root, '../../..');
const assets = path.resolve(root, '../..');
const read = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));
const original = read(path.join(root, '../swu-fz1-refresh/inventory.json'));
const definitions = yaml.load(fs.readFileSync(path.join(workspace, 'game-data/data/buildings/stu-buildings.yaml'), 'utf8')).buildings;
const upgrades = yaml.load(fs.readFileSync(path.join(workspace, 'game-data/data/buildings/stu-building-upgrades.yaml'), 'utf8')).upgrades;
const byId = new Map(definitions.map((item) => [item.id, item]));
const wetCategories = new Set(['wasser_alles', 'wasser_limitiert', 'wasser_synthesizer', 'bergbau_tiefsee', ...(scope === 'all' ? ['standard'] : [])]);
const wetNumbers = new Set([121, 126, 201, 210, 211, 212, 222, 232]);
const roots = definitions.filter((item) => item.visible !== false && item.allowedFieldTypes.some((field) => wetCategories.has(field) || wetNumbers.has(typeof field === 'number' && field >= 10000 ? Math.floor(field / 100) : field)));
// Initial HQ placement explicitly falls back to a non-standard surface field.
const eligible = new Set([...roots.map((item) => item.id), 81010100, 81010300, 82010100, 82010300]);
const edges = [...upgrades.map((item) => [item.fromBuildingId, item.toBuildingId]), ...definitions.flatMap((item) => item.fieldAlternatives.map((alt) => [item.id, alt.alternateBuildingId]))];
let changed = true;
while (changed) {
  changed = false;
  for (const [from, to] of edges) if (eligible.has(from) && !eligible.has(to)) { eligible.add(to); changed = true; }
}
const overrides = new Set([85120100, 85120300, 85130100, 85130300, 13010100, 13010300]);
const pilotIds = new Set([...overrides, 21020300, 11010100, 73010100]);
const families = original.map((item) => {
  const key = item.source.startsWith('ore/') ? item.source.slice(4) : String(item.ids[0]);
  const collection = item.keepDay ? 'swu-fz1-bestand-refresh' : 'swu-fz1-refresh';
  const definition = byId.get(item.ids[0]);
  return { key, ids: item.ids, names: item.names, originalSource: item.source,
    reference: `generated/${collection}/sprites/${key}-tag.png`,
    sourceKind: item.source.startsWith('ore/') || (item.ids.some((id) => String(id).slice(-4,-2) === '01') && item.ids.some((id) => String(id).slice(-4,-2) === '03'))
      ? 'shared' : String(item.ids[0]).endsWith('0300') || String(item.ids[0]).endsWith('0103') ? 'imperial' : 'rebel',
    description: definition?.description ?? item.names.join(', '),
    defaultWater: item.ids.some((id) => byId.get(id)?.allowedFieldTypes.some((field) => typeof field === 'string' && field.startsWith('wasser'))) || key.endsWith('O'),
    environments: [...(overrides.has(item.ids[0]) ? ['default'] : []), ...(item.ids.some((id) => eligible.has(id)) ? ['water'] : []), 'deepwater'] };
});
const jobs = families.flatMap((family) => family.environments.map((environment) => ({
  key: family.key, environment, id: `${family.key}-${environment}`, name: family.names.join(' / '),
  ids: family.ids, reference: family.reference, sourceKind: family.sourceKind,
  description: family.description, status: 'pending',
  dependency: environment !== 'default' && overrides.has(Number(family.key)) ? `${family.key}-default` : null,
  pilot: pilotIds.has(Number(family.key)) && (overrides.has(Number(family.key)) ? environment === 'default' : Number(family.key) === 73010100 ? environment === 'deepwater' : environment === 'water'),
})));
const selection = 'Current/legacy water roots plus upgrade/field-alternative closure and HQ fallback; all inventoried families on open deepwater category. All scope adds generic standard surface compositions.';
if (!fs.existsSync(filename)) fs.writeFileSync(filename, JSON.stringify({ scope, selection, compositionPreviews: [], families, jobs }, null, 2) + '\n');
let inventory = read(filename);
if (process.argv.includes('--sync')) {
  const previous = new Map(inventory.jobs.map((job) => [job.id, job]));
  const productionIds = new Set(jobs.map((job) => job.id));
  const previews = new Map((inventory.compositionPreviews ?? []).map((job) => [job.id, job]));
  for (const job of inventory.jobs) if (!productionIds.has(job.id) && job.status !== 'pending') previews.set(job.id, { ...job, usage: 'composition-only' });
  inventory = { ...inventory, scope, selection, families,
    compositionPreviews: [...previews.values()].filter((job) => !productionIds.has(job.id)),
    jobs: jobs.map((job) => {
      const prior = { ...(previous.get(job.id) ?? previews.get(job.id)) };
      delete prior.usage;
      return { ...job, ...prior, sourceKind: job.sourceKind };
    }) };
  fs.writeFileSync(filename, JSON.stringify(inventory, null, 2) + '\n');
}
if (fs.existsSync(path.join(root, 'STOP')) && (process.argv.includes('--next') || process.argv.includes('--night'))) {
  console.log('[]');
  process.exit(0);
}
if (process.argv.includes('--registry')) {
  const activate = process.argv.includes('--activate');
  if (activate && inventory.jobs.some((job) => job.status !== 'approved')) throw new Error('Cannot activate an incomplete artwork collection');
  if (activate) for (const job of inventory.jobs) {
    if (!job.visualReview) throw new Error(`Missing visual review: ${job.id}`);
    const report = read(path.join(root, job.verification));
    if (!report.originalCellBounds || !report.sheetLineCleanup) throw new Error(`Missing original source verification: ${job.id}`);
    if (report.originalCellBounds.some(([width, height, left, top]) => left <= 2 || top <= 2 || left+width >= 766 || top+height >= 1022)) throw new Error(`Clipped source: ${job.id}`);
    if (report.nightLighting.rawNightSilhouetteIoU < .90 || report.originalSizeRatio < .90) throw new Error(`Failed source verification: ${job.id}`);
    for (const state of ['tag', 'nacht']) {
      const file = path.join(root, 'sprites', `${job.id}-${state}.png`);
      const hash = crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
      if (hash !== job.visualReview.fileHashes[state]) throw new Error(`Artwork changed after visual review: ${job.id}-${state}`);
    }
  }
  const registry = {};
  for (const job of inventory.jobs) {
    registry[job.key] ??= {};
    registry[job.key][job.environment] = `generated/swu-terrain-fz1-v3/sprites/${job.id}`;
    if (activate) for (const state of ['tag', 'nacht']) if (!fs.existsSync(path.join(root, 'sprites', `${job.id}-${state}.png`))) throw new Error(`Missing artwork: ${job.id}-${state}`);
  }
  const differentiation = 'generated/swu-building-differentiation-v1';
  const replacements = read(path.join(assets, differentiation, 'exports.json'));
  for (const { id, prefix: filename = id, sha256 } of replacements) {
    const [key, environment] = id.split('-');
    if (environment === 'default' ? !registry[key] && !byId.has(Number(key)) : !registry[key]?.[environment])
      throw new Error(`Unknown building art variant: ${id}`);
    const prefix = `${differentiation}/sprites/${filename}`;
    if (activate) for (const state of ['tag', 'nacht']) {
      const file = fs.readFileSync(path.join(assets, `${prefix}-${state}.png`));
      if (crypto.createHash('sha256').update(file).digest('hex') !== sha256[`${filename}-${state}.png`])
        throw new Error(`Building replacement changed after export: ${id}-${state}`);
    }
    (registry[key] ??= {})[environment] = prefix;
  }
  const target = path.join(workspace, 'apps/frontend/src/lib/terrain-building-art.generated.ts');
  fs.writeFileSync(target, `// Generated by assets/generated/swu-terrain-fz1-v3/inventory.cjs.\nexport const TERRAIN_BUILDING_ART_ENABLED = ${activate};\nexport const TERRAIN_BUILDING_ART: Readonly<Record<string, Readonly<Partial<Record<'default' | 'water' | 'deepwater', string>>> | undefined>> = ${JSON.stringify(registry, null, 2)};\nexport const DEFAULT_WATER_BUILDING_KEYS: ReadonlySet<string> = new Set(${JSON.stringify(inventory.families.filter((f) => f.defaultWater).map((f) => f.key))});\n`);
}
if (process.argv.includes('--night')) {
  console.log(JSON.stringify(inventory.jobs.filter((job) => job.status === 'needs-night').slice(0, 2)));
} else if (process.argv.includes('--next')) {
  const filterIndex = process.argv.indexOf('--environment');
  const environment = filterIndex >= 0 ? process.argv[filterIndex+1] : null;
  if (environment && !['default','water','deepwater'].includes(environment)) throw new Error('Invalid environment');
  const available = inventory.jobs.filter((job) => job.status === 'pending' && (!environment || job.environment === environment) && (!job.dependency || inventory.jobs.find((candidate) => candidate.id === job.dependency)?.status === 'approved'));
  available.sort((a, b) => Number(b.pilot) - Number(a.pilot) || a.id.localeCompare(b.id));
  console.log(JSON.stringify(available.slice(0, 2)));
} else {
  console.log(JSON.stringify({ families: inventory.families.length, ids: new Set(inventory.families.flatMap((f) => f.ids)).size, jobs: inventory.jobs.length,
    counts: inventory.jobs.reduce((acc, job) => { acc[job.environment] = (acc[job.environment] ?? 0) + 1; return acc; }, {}),
    states: inventory.jobs.reduce((acc, job) => { acc[job.status] = (acc[job.status] ?? 0) + 1; return acc; }, {}) }, null, 2));
}
