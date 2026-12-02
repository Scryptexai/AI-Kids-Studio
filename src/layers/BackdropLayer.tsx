import React from "react";
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from "remotion";
import {MOOD_PALETTES} from "../types/storyboard";
import {flicker} from "../utils/motion";

/**
 * L1_BACKDROP — radial lamp glow + paper/cloth grain texture overlay.
 * Simulates the blencong oil lamp behind the stretched cloth screen.
 */
export const BackdropLayer: React.FC<{mood: keyof typeof MOOD_PALETTES}> = ({
  mood,
}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const palette = MOOD_PALETTES[mood];
  const glowPulse = flicker(frame, 1);

  return (
    <AbsoluteFill style={{backgroundColor: palette.outer}}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        <defs>
          {/* The blencong radial glow, gently flickering */}
          <radialGradient id="lamp-glow" cx="0.5" cy="0.46" r="0.62">
            <stop offset="0" stopColor={palette.glow} stopOpacity={0.95 * glowPulse} />
            <stop offset="0.55" stopColor={palette.mid} stopOpacity={0.85} />
            <stop offset="1" stopColor={palette.outer} stopOpacity={1} />
          </radialGradient>
          {/* Paper/cloth grain: turbulent noise displaced over a warm wash */}
          <filter id="cloth-grain" x="0" y="0" width="100%" height="100%">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.9"
              numOctaves="2"
              seed={7}
              result="noise"
            />
            <feColorMatrix
              in="noise"
              type="matrix"
              values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.06 0"
            />
          </filter>
        </defs>
        {/* warm glow field */}
        <rect x={0} y={0} width={width} height={height} fill="url(#lamp-glow)" />
        {/* vignette to deepen the screen edges */}
        <rect
          x={0}
          y={0}
          width={width}
          height={height}
          fill={palette.outer}
          opacity={0.55}
          style={{
            maskImage:
              "radial-gradient(ellipse at 50% 46%, transparent 40%, black 100%)",
            WebkitMaskImage:
              "radial-gradient(ellipse at 50% 46%, transparent 40%, black 100%)",
          }}
        />
        {/* cloth grain overlay */}
        <rect
          x={0}
          y={0}
          width={width}
          height={height}
          filter="url(#cloth-grain)"
          opacity={0.5}
        />
      </svg>
    </AbsoluteFill>
  );
};
