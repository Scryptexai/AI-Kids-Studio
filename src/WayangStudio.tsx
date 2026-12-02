import React from "react";
import {Composition, Sequence, AbsoluteFill} from "remotion";
import {storyboard, totalDurationInFrames, WIDTH, HEIGHT} from "./utils/storyboard";
import {SceneComposer} from "./components/SceneComposer";

/**
 * WAYANG STUDIO — root Remotion composition.
 * Chains every storyboard scene as a <Sequence> so scene durations are
 * audio-synced to the master timeline. Each scene's local frame starts
 * at zero inside its own sequence.
 */
export const WayangStudio: React.FC = () => {
  return (
    <AbsoluteFill style={{backgroundColor: "#0A0605"}}>
      {storyboard.scenes.map((scene, index) => (
        <Sequence
          key={scene.id}
          durationInFrames={scene.durationInFrames}
          name={scene.name}
        >
          <SceneComposer scene={scene} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

/** Registered root composition. */
export const Root: React.FC = () => {
  return (
    <Composition
      id="wayang-studio"
      component={WayangStudio}
      durationInFrames={totalDurationInFrames}
      width={WIDTH}
      height={HEIGHT}
      fps={storyboard.fps}
    />
  );
};
