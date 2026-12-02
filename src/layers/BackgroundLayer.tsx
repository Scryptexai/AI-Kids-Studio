import React from "react";
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {getAsset} from "../utils/storyboard";
import {eased} from "../utils/motion";

/**
 * L2_BACKGROUND — distant silhouettes (village, temple gate).
 * Low contrast, 2px blur, 0.3x parallax drift.
 */
export const BackgroundLayer: React.FC<{elementIds: string[]; blur: number}> = ({
  elementIds,
  blur,
}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();

  // 0.3x parallax: slow drift across the scene.
  const panX = eased(frame, 0, 180, [-width * 0.04, width * 0.04]) * 0.3;

  return (
    <AbsoluteFill style={{filter: `blur(${blur}px)`, opacity: 0.9}}>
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
    </AbsoluteFill>
  );
};
