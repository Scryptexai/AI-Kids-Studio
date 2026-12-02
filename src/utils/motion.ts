import {interpolate} from "remotion";

/**
 * MOTION UTILITIES — limited-motion, puppet-like easing per spec.
 * All character/camera motion uses the signature cubic-bezier(0.4, 0, 0.2, 1).
 */

/** The signature easing curve: smooth, deliberate, never bouncy. */
export const puppetEasing = (t: number) =>
  // cubic-bezier(0.4, 0, 0.2, 1) sampled via a cubic-bezier evaluator
  cubicBezier(0.4, 0, 0.2, 1, t);

/** Cubic-bezier evaluator (Newton-Raphson) — same math as CSS bezier curves. */
function cubicBezier(
  p1x: number,
  p1y: number,
  p2x: number,
  p2y: number,
  x: number,
): number {
  const cx = 3 * p1x;
  const bx = 3 * (p2x - p1x) - cx;
  const ax = 1 - cx - bx;
  const cy = 3 * p1y;
  const by = 3 * (p2y - p1y) - cy;
  const ay = 1 - cy - by;

  const sampleX = (t: number) => ((ax * t + bx) * t + cx) * t;
  const sampleY = (t: number) => ((ay * t + by) * t + cy) * t;
  const sampleDX = (t: number) => (3 * ax * t + 2 * bx) * t + cx;

  let t = x;
  for (let i = 0; i < 8; i++) {
    const error = sampleX(t) - x;
    if (Math.abs(error) < 1e-6) break;
    const d = sampleDX(t);
    if (Math.abs(d) < 1e-6) break;
    t -= error / d;
  }
  return sampleY(t);
}

/** Smooth frame-range interpolation with the signature easing. */
export function eased(
  frame: number,
  from: number,
  to: number,
  output: [number, number],
): number {
  return interpolate(frame, [from, to], output, {
    easing: puppetEasing,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
}

/**
 * Slow breathing oscillation for the torso — low amplitude, ~4s period.
 * Puppet-like: deliberate and subtle.
 */
export function breathing(frame: number, amplitude = 0.012): number {
  return Math.sin((frame / 120) * Math.PI * 2) * amplitude;
}

/** Gentle sway for hair/cloth — slow period, slight phase offset. */
export function sway(frame: number, amplitudeDeg = 3, periodFrames = 240): number {
  return Math.sin((frame / periodFrames) * Math.PI * 2) * amplitudeDeg;
}

/**
 * Slow walking cycle for legs — full period ~2s, stiff puppet gait
 * (no bounce: symmetric duty cycle).
 */
export function walkCycle(frame: number, phaseOffset = 0): number {
  return Math.sin(((frame / 60) + phaseOffset) * Math.PI * 2);
}

/** Flickering lantern glow — subtle opacity/scale oscillation. */
export function flicker(frame: number, base = 1): number {
  const wobble = Math.sin(frame * 0.37) * 0.04 + Math.sin(frame * 0.93) * 0.02;
  return base + wobble;
}
