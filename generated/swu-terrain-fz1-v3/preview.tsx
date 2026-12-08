import { createElement } from 'react';
import { createRoot } from 'react-dom/client';
import { FieldCell } from '../../../apps/frontend/src/pages/colonies/components/FieldCell';
import type { ColonyField } from '../../../apps/frontend/src/pages/colonies/types';
import { TERRAIN_BUILDING_ART_SOURCE } from '../../../apps/frontend/src/lib/terrain-building-art';
import '../../../apps/frontend/src/styles.css';

type Job = {
  id: string;
  key: string;
  name: string;
  environment: 'default' | 'water' | 'deepwater';
  ids: number[];
  pilot: boolean;
  status: string;
};
function isJob(value: unknown): value is Job {
  return (
    typeof value === 'object' &&
    value !== null &&
    'id' in value &&
    typeof value.id === 'string' &&
    'key' in value &&
    typeof value.key === 'string' &&
    'name' in value &&
    typeof value.name === 'string' &&
    'environment' in value &&
    ['default', 'water', 'deepwater'].some(
      (env) => env === value.environment,
    ) &&
    'ids' in value &&
    Array.isArray(value.ids) &&
    value.ids.length > 0 &&
    value.ids.every((id) => typeof id === 'number') &&
    'pilot' in value &&
    typeof value.pilot === 'boolean' &&
    'status' in value &&
    typeof value.status === 'string'
  );
}
function fieldFor(job: Job, index: number): ColonyField {
  const buildingId = job.ids[0];
  if (buildingId === undefined) throw new Error('Missing building ID');
  const orbital = job.environment === 'default' && job.key.startsWith('851');
  return {
    id: index + 1,
    fieldIndex: index + 1,
    fieldType: orbital ? 900 : job.environment === 'default' ? 101 : 201,
    terrainTileId: orbital
      ? 'OO10'
      : job.environment === 'default'
        ? 'C119'
        : job.environment === 'water'
          ? 'C410'
          : 'U401',
    layer: orbital
      ? 'ORBIT'
      : job.environment === 'deepwater'
        ? 'UNDERGROUND'
        : 'SURFACE',
    buildingId,
    isBuilding: false,
    isActive: true,
    buildProgress: 100,
    buildFinishesAt: null,
  };
}
const data: unknown = await (
  await fetch('/assets/generated/swu-terrain-fz1-v3/inventory.json')
).json();
if (
  typeof data !== 'object' ||
  data === null ||
  !('jobs' in data) ||
  !Array.isArray(data.jobs)
)
  throw new Error('Invalid preview inventory');
const query = new URLSearchParams(location.search);
const production = data.jobs.filter(isJob);
const requested = query.get('jobs')?.split(',');
const selected = (
  requested
    ? requested.map((id) => {
        const job = production.find((entry) => entry.id === id);
        if (job) return job;
        const key = id.replace(/-default$/, '');
        const family = production.find((entry) => entry.key === key);
        if (id !== `${key}-default`)
          throw new Error(`Unknown preview job: ${id}`);
        if (family) return { ...family, id, environment: 'default' as const };
        if (
          !/^\d+$/.test(key) ||
          !TERRAIN_BUILDING_ART_SOURCE.registry[key]?.default
        )
          throw new Error(`Unknown preview job: ${id}`);
        return {
          id,
          key,
          ids: [Number(key)],
          name: key,
          environment: 'default' as const,
          pilot: false,
          status: 'approved',
        };
      })
    : production
)
  .filter((job) => ['exported', 'approved'].includes(job.status))
  .filter((job) => requested || query.get('mode') === 'all' || job.pilot);
const page = Math.max(0, Number(query.get('page') ?? 0));
const jobs = selected.slice(page * 18, page * 18 + 18);
const scenario = query.get('scenario') ?? 'normal';
// This switch belongs only to this isolated developer preview document.
// The production generated enable flag is not modified.
TERRAIN_BUILDING_ART_SOURCE.enabled = true;
const cells = jobs.map((job, index) => {
  const field = fieldFor(job, index);
  if (scenario === 'construction') {
    field.isBuilding = true;
    field.buildProgressPercent = 50;
  }
  if (scenario === 'damaged') {
    field.integrity = 50;
    field.maxIntegrity = 100;
  }
  if (scenario === 'admin') {
    field.locked = true;
    field.adminPreview = true;
  }
  return createElement(
    'section',
    {
      key: job.id,
      'data-job': job.id,
      'data-environment': job.environment,
      style: { padding: 12, background: '#17232e', minWidth: 300 },
    },
    createElement(
      'div',
      { style: { marginBottom: 12, fontSize: 13, color: '#e7edf3' } },
      `${job.name} · ${job.id}`,
    ),
    createElement(
      'div',
      { style: { display: 'flex', gap: 24 } },
      ...(['day', 'night'] satisfies Array<'day' | 'night'>).map((timeState) =>
        createElement(
          'div',
          { key: timeState },
          createElement(
            'div',
            { style: { width: 64, height: 64 } },
            createElement(FieldCell, {
              field,
              buildingId: field.buildingId ?? undefined,
              isSelected: false,
              isHighlighted: false,
              isReplacement: false,
              isBuildMode: false,
              isFieldActive: scenario !== 'inactive',
              readOnly: true,
              timeState,
              onClick: () => {},
            }),
          ),
          createElement(
            'small',
            { style: { color: '#c5d1dc' } },
            timeState === 'day' ? 'Tag' : 'Nacht',
          ),
        ),
      ),
    ),
  );
});
createRoot(document.getElementById('root') ?? document.body).render(
  createElement(
    'main',
    { style: { padding: 20, background: '#0d141c', minHeight: '100vh' } },
    createElement(
      'h1',
      {
        'data-job-count': selected.length,
        'data-production-count': data.jobs.length,
        style: { color: '#e7edf3', fontSize: 20, marginBottom: 20 },
      },
      `Echte FieldCell · 64 × 64 px · ${scenario}`,
    ),
    createElement(
      'div',
      {
        style: {
          display: 'grid',
          gridTemplateColumns: 'repeat(3, minmax(300px, 1fr))',
          gap: 10,
        },
      },
      ...cells,
    ),
  ),
);
setTimeout(
  () =>
    document.querySelectorAll('img').forEach((image) => {
      image.loading = 'eager';
    }),
  100,
);
