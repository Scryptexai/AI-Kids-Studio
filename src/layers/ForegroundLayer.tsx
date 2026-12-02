import React from "react";
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {getAsset} from "../utils/storyboard";
import {eased} from "../utils/motion";

/**
 * L5_FOREGROUND_FRAMING — extreme dark silhouettes (door frames, tree
 * branches, shoulders) with heavy Gaussian blur (6-12px) for cinematic
 * depth of field. Moves at 1.6x during parallax.
 */
export const ForegroundLayer: React.FC<{
  elementIds: string[];
  blur: number;
  /** optional foreground wipe transition between scenes */
  wipe?: {fromFrame: number; toFrame: number};
}> = ({elementIds, blur, wipe}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();

  // 1.6x parallax drift (strongest of the stack).
  const panX = eased(frame, 0, 180, [-width * 0.05, width * 0.05]) * 1.6;

  // Foreground wipe: black pillar sweeps across to transition scenes.
  const wipeProgress =
    wipe && frame >= wipe.fromFrame && frame <= wipe.toFrame
      ? eased(frame, wipe.fromFrame, wipe.toFrame, [0, 1])
      : 0;
  const wipeX = wipeProgress > 0 ? -width + wipeProgress * width * 2 : -width * 2;

  return (
    <AbsoluteFill style={{filter: `blur(${blur}px)`}}>
      <svg
        width={width}
        height={height}
        viewBox={`0 0 ${width} ${height}`}
        style={{transform: `translateX(${panX}px)`}}
      >
        {elementIds.map((id) => {
          const asset = getAsset(id);
          if (!asset) return null;
          return (
            <image
              key={id}
              href={staticFile(asset.asset)}
              x={0}
              y={0}
              width={width}
              height={height}
              preserveAspectRatio="xMidYMax slice"
            />
          );
        })}
      </svg>

      {/* Foreground wipe pillar (solid black, sweeps across) */}
      {wipe && wipeProgress > 0 && (
        <div
          style={{
            position: "absolute",
            top: 0,
            left: wipeX,
            width: width * 0.35,
            height: "100%",
            backgroundColor: "#000",
          }}
        />
      )}
    </AbsoluteFill>
  );
};
