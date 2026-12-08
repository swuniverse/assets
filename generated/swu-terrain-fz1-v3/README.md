# Terrain building artwork

The production inventory contains 251 day/night pairs: 27 surface-water variants, 218 deepwater variants, and six redesigned default buildings.

`inventory.cjs --sync --scope current` derives surface-water families from current and legacy water categories, upgrades, field alternatives, and HQ initialization fallback. It excludes generic standard surface compositions. Every existing FZ1 family has a deepwater variant for the open U401 category. `--scope all` includes additional standard surface compositions. The saved scope survives later synchronization.

`inventory.json` separates production jobs from `compositionPreviews`. The floating housing preview belongs to the latter. Production paths refer only to production jobs.

The runner exports completed requests one at a time. Inventory synchronization and visual approvals occur between generation batches.

`generation/` retains each exact GPT-Image-2 MCP prompt, reference, source filename, requested quality, and tool metadata. `prompts.cjs` produces the prompts. `mcp-batch.js` runs through Codex tool bindings with at most two requests in flight and at least 13 seconds between starts.

`export.py` keys the magenta backdrop, aligns the two source silhouettes, and applies a common crop and scale. Runtime sprites are 256px RGBA. Masters are 512px RGBA.

Before alignment, `sheet_lines.py` removes isolated neutral separator lines and single neutral pixels in the outer 12px of each cell. Lines connected to a hull remain for clipping rejection. The report records removed columns and pixels. Regression checks use the actual divider and edge-pixel failures and preserve every other RGBA byte.

`relight.py` derives night brightness and operating lamps from the generated night source while retaining the day geometry. Final night alpha equals day alpha byte-for-byte. The source-night overlap is measured after keying, alignment, and resizing, before relighting. It must be at least 0.90 at full precision. Final alpha agreement is a property of processing, not a claim about the raw model output.

`gallery.py` shows day/night pairs on actual terrain at 64px. Each gallery has a manifest of its jobs. `approve-gallery.cjs` records visual findings and hashes of approved sprites. Registry activation rejects incomplete jobs and sprites changed after visual review.

`verify.py` checks production coverage, source evidence, dimensions, transparency, pixel hashes, and exact day/night alpha. `dev-browser-all.js` verifies every pair in the real FieldCell component and samples construction, inactive, damaged, and admin states. The isolated `preview.html` enables the registry only in that preview document.

The production registry was enabled on 2026-12-08 after all 251 pairs passed visual and technical checks. `verification/approved-refresh.json` records 78 refreshed source reports with identical RGBA pixels. `verification/collection.json` contains the complete pixel and source results.

`browser/terrain-browser-all.json` records all 251 pairs across 14 pages and eight pilot buildings in five states. The screenshots are in `browser/`. `verification/frontend-checks.json` records the final commands and exit codes. All 1,359 tests across 184 files, the full frontend typecheck, the build, and both diff checks passed.
