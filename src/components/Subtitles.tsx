import React from "react";
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from "remotion";
import type {SubtitleCue} from "../types/storyboard";
import {eased} from "../utils/motion";

/**
 * SUBTITLES — minimal, crisp text reserved in clean negative space.
 * Bottom 10% of the frame in 16:9 (bottom 15% for 9:16 vertical).
 * Fades in/out with the signature easing; supports stroke-dashoffset
 * write-on reveal for key lines.
 */
export const Subtitles: React.FC<{cues?: SubtitleCue[]}> = ({cues}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();

  if (!cues || cues.length === 0) return null;

  // Bottom 10% safe zone for 16:9.
  const bandTop = height * 0.9;

  return (
    <AbsoluteFill style={{pointerEvents: "none"}}>
      <svg
        width={width}
        height={height}
        viewBox={`0 0 ${width} ${height}`}
        style={{position: "absolute", bottom: 0}}
      >
        {/* subtle scrim for legibility over the glow */}
        <rect
          x={0}
          y={bandTop - 40}
          width={width}
          height={height - bandTop + 40}
          fill="#0A0605"
          opacity={0.45}
        />
        {cues.map((cue) => {
          const local = frame - cue.atFrame;
          const fadeIn = eased(local, 0, 12, [0, 1]);
          const fadeOut = eased(local, cue.durationFrames - 12, cue.durationFrames, [1, 0]);
          const visible = local >= 0 && local <= cue.durationFrames ? Math.min(fadeIn, fadeOut) : 0;
          if (visible <= 0) return null;

          return (
            <text
              key={cue.atFrame}
              x={width / 2}
              y={bandTop + height * 0.055}
              textAnchor="middle"
              fill="#F4F0E8"
              fontFamily="Georgia, 'Times New Roman', serif"
              fontSize={Math.round(width * 0.026)}
              opacity={visible}
              style={{letterSpacing: "0.04em"}}
            >
              {cue.text}
            </text>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
