#!/usr/bin/env node
/**
 * STORYBOARD VALIDATOR
 * Validates storyboard/storyboard.json against the v1 schema:
 *   - required fields, mood/palette keys, layer stack completeness
 *   - asset references resolve to files in /assets
 *   - durations are positive, anchors within scene bounds
 *   - visual anchor rule: 1-2 white anchors per character
 * Exit code 1 on any failure.
 */
import {readFileSync, existsSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {dirname, join} from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");
const sbPath = join(root, "storyboard", "storyboard.json");

const errors = [];
const warns = [];

if (!existsSync(sbPath)) {
  console.error(`✗ storyboard not found: ${sbPath}`);
  process.exit(1);
}

const sb = JSON.parse(readFileSync(sbPath, "utf8"));

const MOODS = ["amberGlow", "coldDark", "paleMist"];
const CAMERA_MOVES = ["pushIn", "panLeft", "panRight", "parallax", "static"];
const LAYERS = [
  "L1_Backdrop",
  "L2_Background",
  "L3_Midground_Action",
  "L4_VFX_Lighting",
  "L5_Foreground_Framing",
];

// ---- top level ----
for (const key of ["version", "title", "fps", "format", "assets", "scenes"]) {
  if (!(key in sb)) errors.push(`missing top-level field: ${key}`);
}
if (sb.fps !== 30) warns.push(`fps is ${sb.fps} (spec target: 30)`);
if (!/^(\d+)x(\d+)$/.test(sb.format ?? "")) errors.push(`invalid format: ${sb.format}`);

// ---- assets ----
const assetIds = new Set();
for (const c of sb.assets?.characters ?? []) {
  assetIds.add(c.id);
  if (!c.asset || !existsSync(join(root, "public", c.asset))) {
    errors.push(`character rig asset not found: ${c.asset ?? c.id}`);
  }
  if (!Array.isArray(c.anchors) || c.anchors.length < 1 || c.anchors.length > 2) {
    errors.push(
      `visual anchor rule: character "${c.id}" must have 1-2 anchors, got ${c.anchors?.length}`,
    );
  }
  if (!c.groups || typeof c.groups.root !== "string") {
    errors.push(`character "${c.id}" missing rig group mapping`);
  }
}
for (const p of [...(sb.assets?.props ?? []), ...(sb.assets?.environments ?? [])]) {
  assetIds.add(p.id);
  if (!p.asset || !existsSync(join(root, "public", p.asset))) {
    errors.push(`asset not found: ${p.asset ?? p.id}`);
  }
}

// ---- scenes ----
let cursor = 0;
for (const [i, scene] of (sb.scenes ?? []).entries()) {
  const label = scene.id ?? `scene[${i}]`;
  if (!MOODS.includes(scene.mood)) errors.push(`${label}: invalid mood "${scene.mood}"`);
  if (!CAMERA_MOVES.includes(scene.camera)) errors.push(`${label}: invalid camera "${scene.camera}"`);
  if (!(scene.durationInFrames > 0)) errors.push(`${label}: durationInFrames must be > 0`);
  if (scene.durationInFrames > 30 * 30) warns.push(`${label}: long scene (${scene.durationInFrames} frames)`);

  // scene chaining (audio-synced timeline: cumulative from previous scenes)
  if (scene.startFrame !== undefined && scene.startFrame !== cursor) {
    warns.push(`${label}: declared startFrame ${scene.startFrame}, expected cumulative ${cursor}`);
  }
  cursor += scene.durationInFrames ?? 0;

  // layer stack
  for (const layer of LAYERS) {
    const ls = scene.layers?.[layer];
    if (!ls) errors.push(`${label}: missing layer ${layer}`);
    if (ls && !Array.isArray(ls.elements)) errors.push(`${label}: layer ${layer} missing elements[]`);
    if (ls && typeof ls.blur !== "number") errors.push(`${label}: layer ${layer} missing blur`);
    if (ls && typeof ls.parallax !== "number") errors.push(`${label}: layer ${layer} missing parallax`);
    // layer blur sanity per spec
    if (ls) {
      if (layer === "L3_Midground_Action" && ls.blur !== 0)
        warns.push(`${label}: L3 should be sharp (0px blur), got ${ls.blur}`);
      if (layer === "L5_Foreground_Framing" && (ls.blur < 6 || ls.blur > 12))
        warns.push(`${label}: L5 blur ${ls.blur} outside cinematic 6-12px range`);
      if (layer === "L2_Background" && ls.blur !== 2)
        warns.push(`${label}: L2 blur ${ls.blur}, spec suggests 2px`);
    }
  }

  // asset references resolve
  for (const id of [
    ...scene.characters,
    ...(scene.layers?.L3_Midground_Action?.elements ?? []),
    ...(scene.layers?.L4_VFX_Lighting?.elements ?? []),
    ...(scene.layers?.L5_Foreground_Framing?.elements ?? []),
  ]) {
    if (!assetIds.has(id)) errors.push(`${label}: unknown asset/character reference "${id}"`);
  }

  // anchors within bounds
  for (const a of scene.anchors ?? []) {
    if (a.fromFrame < 0 || a.toFrame > scene.durationInFrames) {
      errors.push(`${label}: anchor ${a.kind} out of scene bounds (0-${scene.durationInFrames})`);
    }
  }

  // subtitles in safe zone cues
  for (const cue of scene.subtitles ?? []) {
    if (cue.atFrame < 0 || cue.atFrame + cue.durationFrames > scene.durationInFrames) {
      errors.push(`${label}: subtitle cue exceeds scene duration`);
    }
  }
}

// ---- report ----
if (errors.length > 0) {
  console.error("\n✗ STORYBOARD INVALID");
  for (const e of errors) console.error(`  • ${e}`);
}
if (warns.length > 0) {
  console.log("\n⚠ WARNINGS");
  for (const w of warns) console.log(`  • ${w}`);
}
if (errors.length === 0) {
  console.log("✓ STORYBOARD VALID");
  console.log(`  ${sb.scenes.length} scene(s), ${cursor} frames total @ ${sb.fps}fps (~${(cursor / sb.fps).toFixed(1)}s)`);
  for (const s of sb.scenes) {
    console.log(`  - ${s.id}: "${s.name}" [${s.mood}/${s.camera}] ${s.durationInFrames}f`);
  }
}

process.exit(errors.length === 0 ? 0 : 1);
