import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {BackdropLayer} from "../layers/BackdropLayer";
import {BackgroundLayer} from "../layers/BackgroundLayer";
import {MidgroundLayer} from "../layers/MidgroundLayer";
import {VfxLightingLayer} from "../layers/VfxLightingLayer";
import {ForegroundLayer} from "../layers/ForegroundLayer";
import {Subtitles} from "../components/Subtitles";
import type {Scene} from "../types/storyboard";

/**
 * SCENE COMPOSER — renders the 5-layer stack for one scene:
 *   L1_Backdrop < L2_Background < L3_Midground_Action <
 *   L4_VFX_Lighting < L5_Foreground_Framing
 *
 * Every layer reads its spec (elements, blur, parallax, micro) from
 * the storyboard and applies programmatic keyframe interpolation.
 */
export const SceneComposer: React.FC<{scene: Scene}> = ({scene}) => {
  const frame = useCurrentFrame();
  const {layers, mood, effects} = scene;

  return (
    <AbsoluteFill style={{backgroundColor: "#0A0605"}}>
      {/* L1 — radial lamp glow + cloth grain */}
      <BackdropLayer mood={mood} />

      {/* L2 — distant silhouettes, 2px blur, 0.3x parallax */}
      <BackgroundLayer
        elementIds={layers.L2_Background.elements}
        blur={layers.L2_Background.blur}
      />

      {/* L3 — sharp characters + props, continuous push-in */}
      <MidgroundLayer
        characterIds={scene.characters}
        elementIds={layers.L3_Midground_Action.elements.filter(
          (id) => !scene.characters.includes(id),
        )}
        blur={layers.L3_Midground_Action.blur}
      />

      {/* L4 — volumetric light, smoke, dust, cast shadows */}
      <VfxLightingLayer
        elementIds={layers.L4_VFX_Lighting.elements}
        blur={layers.L4_VFX_Lighting.blur}
        lightCone={effects?.lightCone}
        castShadow={effects?.castShadow}
      />

      {/* L5 — heavy-blur framing, 1.6x parallax, foreground wipes */}
      <ForegroundLayer
        elementIds={layers.L5_Foreground_Framing.elements}
        blur={layers.L5_Foreground_Framing.blur}
        wipe={effects?.foregroundWipe}
      />

      {/* Clean subtitle band (bottom 10% in 16:9) */}
      <Subtitles cues={scene.subtitles} />
    </AbsoluteFill>
  );
};
