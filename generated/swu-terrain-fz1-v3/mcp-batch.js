// Run with functions.exec's tool bindings, not Node or an image SDK.
// config: { mode: 'pilot' | 'series' | 'night', maxJobs: number }
const directory = '/Users/TMUNDIN/git/github.com/swuniverse/core/assets/generated/swu-terrain-fz1-v3';
let nextAllowed = load('terrainImageNextStart') ?? 0;
let produced = 0;
const failures = [];

async function saveMetadata(identifier, value) {
  const filename = `${directory}/generation/${identifier}.json`;
  const old = await tools.exec_command({ cmd: `cat ${filename}`, max_output_tokens: 18000 });
  if (old.exit_code === 0) {
    await tools.apply_patch(`*** Begin Patch\n*** Add File: ${directory}/generation/${identifier}-previous-${Date.now()}.json\n+${old.output.trimEnd().replace(/\n/g, '\n+')}\n*** End Patch`);
    await tools.apply_patch(`*** Begin Patch\n*** Update File: ${filename}\n@@\n-${old.output.trimEnd().replace(/\n/g, '\n-')}\n+${JSON.stringify(value, null, 2).replace(/\n/g, '\n+')}\n*** End Patch`);
  } else {
    await tools.apply_patch(`*** Begin Patch\n*** Add File: ${filename}\n+${JSON.stringify(value, null, 2).replace(/\n/g, '\n+')}\n*** End Patch`);
  }
}

while (produced < config.maxJobs) {
  const next = await tools.exec_command({
    cmd: `node assets/generated/swu-terrain-fz1-v3/inventory.cjs ${config.mode === 'night' ? '--night' : '--next'}${config.environment ? ' --environment '+config.environment : ''}`,
    max_output_tokens: 4000,
  });
  const jobs = JSON.parse(next.output).filter((job) => config.mode !== 'pilot' || job.pilot).slice(0, config.maxJobs - produced);
  if (!jobs.length) break;
  const prepared = [];
  for (const job of jobs) {
    const command = config.mode === 'night' ? 'prepare-night.cjs' : 'prompts.cjs';
    const result = await tools.exec_command({ cmd: `node assets/generated/swu-terrain-fz1-v3/${command} ${job.id}`, max_output_tokens: 6500 });
    if (result.exit_code !== 0) throw new Error(result.output);
    prepared.push({ ...JSON.parse(result.output), job });
  }
  const results = await Promise.allSettled(prepared.map(async (item) => {
    const slot = Math.max(Date.now(), nextAllowed);
    nextAllowed = slot + 13000;
    if (slot > Date.now()) await new Promise((resolve) => setTimeout(resolve, slot - Date.now()));
    const result = await tools.mcp__gpt_image_2__edit_image({
      images: [item.reference], prompt: item.prompt,
      size: config.mode === 'night' ? '768x1024' : '1536x1024',
      quality: config.quality ?? 'high', output_format: 'png', background: 'opaque',
      output_dir: directory, filename_prefix: `${item.job.id}${config.mode === 'night' ? '-night-correction' : ''}`,
    });
    if (result.isError || !result.structuredContent?.images?.length) throw new Error(JSON.stringify(result.content));
    notify({ generated: item.job.id, mode: config.mode });
    return { ...result.structuredContent, reference: item.reference, ...(item.daySource ? { daySource: item.daySource } : {}) };
  }));
  for (let index = 0; index < results.length; index++) {
    const job = prepared[index].job;
    const result = results[index];
    if (result.status === 'rejected') {
      failures.push({ id: job.id, error: String(result.reason) });
      notify(failures.at(-1));
      continue;
    }
    await saveMetadata(`${job.id}${config.mode === 'night' ? '-night' : ''}`, result.value);
    let output = await tools.exec_command({ cmd: `python3 assets/generated/swu-terrain-fz1-v3/export.py ${job.id}`, max_output_tokens: 2200, yield_time_ms: 1000 });
    while (output.session_id && output.exit_code === undefined) {
      output = await tools.write_stdin({ session_id: output.session_id, chars: '', yield_time_ms: 1000, max_output_tokens: 2200 });
    }
    if (output.exit_code !== 0) {
      failures.push({ id: job.id, error: output.output });
      await tools.exec_command({ cmd: `node assets/generated/swu-terrain-fz1-v3/job-status.cjs ${job.id} needs-regeneration`, max_output_tokens: 1000 });
      notify(failures.at(-1));
    } else notify(output.output.trim());
    produced++;
  }
  if (failures.length) break;
  await yield_control();
}
store('terrainImageNextStart', nextAllowed);
text({ produced, mode: config.mode, failures });
