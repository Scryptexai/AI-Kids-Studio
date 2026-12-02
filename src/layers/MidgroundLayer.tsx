import React from "react";
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {getAsset, getRig} from "../utils/storyboard";
import {eased, flicker} from "../utils/motion";
import {LanternBearerRig} from "../rigs/LanternBearerRig";
import {RimLightOverlay} from "../rigs/RimLightOverlay";

/**
 * L3_MIDGROUND_ACTION — sharp (0px blur) characters, props, interactive
 * objects. Continuous slow push-in (1.0 -> 1.08) applied here.
 */
export const MidgroundLayer: React.FC<{
  characterIds: string[];
  elementIds: string[];
  blur: number;
  /** push-in target for this scene's camera */
  pushInFrom?: number;
  pushInTo?: number;
}> = ({characterIds, elementIds, blur, pushInFrom = 0, pushInTo = 450}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();

  const cameraScale = eased(frame, pushInFrom, pushInTo, [1, 1.08]);

  return (
    <AbsoluteFill style={{filter: `blur(${blur}px)`}}>
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `scale(${cameraScale})`,
          transformOrigin: "center center",
        }}
      >
        {/* Props: blencong lantern with flickering glow */}
        {elementIds.map((id) => {
          const asset = getAsset(id);
          if (!asset) return null;
          const isLantern = id.includes("lantern");
          const flick = isLantern ? flicker(frame) : 1;
          return (
            <div
              key={id}
              style={{
                position: "absolute",
                left: asset.x * width - asset.scale * 60 * flick,
                top: asset.y * height - asset.scale * 80 * flick,
                width: asset.scale * 120 * flick,
                height: asset.scale * 160 * flick,
                transform: `scale(${asset.scale * flick})`,
                transformOrigin: "center center",
              }}
            >
              <img src={staticFile(asset.asset)} width="120" height="160" alt="" />
            </div>
          );
        })}

        {/* Characters with animated rigs */}
        {characterIds.map((id, index) => {
          const rig = getRig(id);
          if (!rig) return null;
          // Position characters on the stage, offset for multi-character scenes.
          const stageX = width * (0.5 + (index - (characterIds.length - 1) / 2) * 0.22);
          const stageY = height * 0.78;
          return (
            <div key={id} style={{position: "relative", width: 0, height: 0}}>
              <LanternBearerRig
                frame={frame}
                stageX={stageX}
                stageY={stageY}
                scale={rig.scale}
                cameraScale={cameraScale}
              />
              {/* Rim lighting on close-up overlapping silhouettes */}
              <RimLightOverlay
                frame={frame}
                stageX={stageX}
                stageY={stageY}
                scale={rig.scale}
                cameraScale={cameraScale}
                enabled={characterIds.length >= 1}
              />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
