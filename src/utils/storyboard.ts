import storyboardData from "../../storyboard/storyboard.json";
import type {Storyboard} from "../types/storyboard";

/**
 * STORYBOARD LOADER — parses storyboard.json into a typed object.
 * The Scene Composer reads this; scene durations are audio-synced.
 */

export const storyboard: Storyboard = storyboardData as Storyboard;

/** Master composition duration in frames = sum of all scene durations. */
export const totalDurationInFrames = storyboard.scenes.reduce(
  (sum, scene) => sum + scene.durationInFrames,
  0,
);

/** Composition dimensions from the storyboard format. */
export const [WIDTH, HEIGHT] = storyboard.format.split("x").map(Number);

/** Find a character rig by id. */
export function getRig(id: string) {
  return storyboard.assets.characters.find((c) => c.id === id);
}

/** Find a prop/environment asset by id (props + environments pooled). */
export function getAsset(id: string) {
  return [
    ...storyboard.assets.props,
    ...storyboard.assets.environments,
  ].find((a) => a.id === id);
}

/** Get the mood palette for a scene. */
export function getMood(mood: Storyboard["scenes"][number]["mood"]) {
  // Resolve via the typed palette map.
  const palettes: Record<string, {glow: string; mid: string; outer: string}> = {
    amberGlow: {glow: "#E07A22", mid: "#5C240B", outer: "#0A0605"},
    coldDark: {glow: "#1E3254", mid: "#05080F", outer: "#03050A"},
    paleMist: {glow: "#D4C7B4", mid: "#4A4238", outer: "#2A2620"},
  };
  return palettes[mood];
}
