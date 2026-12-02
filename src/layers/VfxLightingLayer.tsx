import React from "react";
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from "remotion";
import {getAsset} from "../utils/storyboard";
import {eased, flicker} from "../utils/motion";

/**
 * L4_VFX_LIGHTING — volumetric light cones, rising incense smoke,
 * floating dust motes, cast shadows. All on the lighting layer above
 * action but below foreground framing.
 */
export const VfxLightingLayer: React.FC<{
  elementIds: string[];
  blur: number;
  /** light cone config from scene.effects.lightCone */
  lightCone?: {x: number; y: number; spreadDeg: number; intensity: number};
  /** cast shadow config */
  castShadow?: {elementId: string; onWall: boolean};
}> = ({elementIds, blur, lightCone, castShadow}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();

  return (
    <AbsoluteFill style={{filter: `blur(${blur}px)`}}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        <defs>
          {/* volumetric cone gradient */}
          <linearGradient id="light-cone" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#F2994A" stopOpacity="0.55" />
            <stop offset="1" stopColor="#E07A22" stopOpacity="0" />
          </linearGradient>
          <filter id="soft-blur">
            <feGaussianBlur stdDeviation="6" />
          </filter>
        </defs>

        {/* ===== VOLUMETRIC LIGHT CONE (doors / lantern) ===== */}
        {lightCone && (
          <g
            transform={`translate(${lightCone.x * width} ${lightCone.y * height})`}
            opacity={lightCone.intensity * flicker(frame, 1)}
          >
            <polygon
              points={conePoints(lightCone.spreadDeg, height * 0.55)}
              fill="url(#light-cone)"
              filter="url(#soft-blur)"
            />
          </g>
        )}

        {/* ===== RISING INCENSE SMOKE ===== */}
        {elementIds.map((id) => {
          const asset = getAsset(id);
          if (!asset) return null;
          const smokeX = asset.x * width;
          const smokeY = asset.y * height;
          return <SmokeRise key={id} x={smokeX} y={smokeY} frame={frame} />;
        })}

        {/* ===== CAST SHADOW (blurred dark silhouette on ground) ===== */}
        {castShadow && castShadow.elementId === "lantern-bearer" && (
          <g filter="url(#soft-blur)" opacity={0.5}>
            <ellipse
              cx={width * 0.5}
              cy={height * 0.82}
              rx={120}
              ry={22}
              fill="#050302"
            />
          </g>
        )}

        {/* ===== FLOATING DUST MOTES ===== */}
        <DustMotes frame={frame} count={24} width={width} height={height} />
      </svg>
    </AbsoluteFill>
  );
};

/** A volumetric light cone polygon from a point source downward. */
const conePoints = (spreadDeg: number, length: number): string => {
  const rad = (spreadDeg * Math.PI) / 180;
  const half = Math.tan(rad / 2) * length;
  return `0,0 ${-half},${length} ${half},${length}`;
};

/** Rising smoke wisp: SVG turbulence-displaced path climbing slowly. */
const SmokeRise: React.FC<{x: number; y: number; frame: number}> = ({
  x,
  y,
  frame,
}) => {
  const rise = eased(frame, 0, 120, [0, -160]);
  const drift = Math.sin(frame * 0.05) * 14;
  const opacity = eased(frame, 0, 60, [0, 0.45]) * eased(frame, 100, 120, [1, 0]);
  const scale = eased(frame, 0, 120, [0.5, 1.4]);

  return (
    <g transform={`translate(${x + drift} ${y + rise}) scale(${scale})`} opacity={opacity}>
      <filter id="smoke-turb" x="-50%" y="-50%" width="200%" height="200%">
        <feTurbulence
          type="fractalNoise"
          baseFrequency="0.02"
          numOctaves="3"
          seed={3}
          result="turb"
        />
        <feDisplacementMap in="SourceGraphic" in2="turb" scale={24} />
      </filter>
      <path
        d="M0 0 C -14 -40 14 -80 -4 -130"
        stroke="#D8CBB8"
        strokeWidth="14"
        strokeLinecap="round"
        fill="none"
        opacity="0.6"
        filter="url(#smoke-turb)"
      />
    </g>
  );
};

/** Floating dust motes — slow drift, gentle opacity twinkle. */
const DustMotes: React.FC<{
  frame: number;
  count: number;
  width: number;
  height: number;
}> = ({frame, count, width, height}) => {
  const motes = Array.from({length: count}, (_, i) => {
    const seed = i * 137.5;
    const baseX = (seed * 1.618) % width;
    const baseY = (seed * 0.917) % height;
    const x = baseX + Math.sin(frame * 0.01 + i) * 20;
    const y = baseY - ((frame * 0.15 + i * 30) % (height + 40));
    const opacity = 0.2 + Math.abs(Math.sin(frame * 0.03 + i)) * 0.3;
    return (
      <circle key={i} cx={x} cy={y} r={1 + (i % 3) * 0.6} fill="#F4F0E8" opacity={opacity} />
    );
  });
  return <>{motes}</>;
};
