/**
 * STORYBOARD.JSON SCHEMA (v1) — Wayang/Kelir Pipeline
 * ------------------------------------------------------------------
 * The storyboard is the single source of truth for the render.
 * The Scene Composer reads it and maps every field onto a Remotion
 * composition: palettes, camera moves, 5-layer stack, rig animations.
 *
 * Timeline model:
 *   - The composition runs at `fps` (default 30).
 *   - `durationInFrames` of the master composition = sum of scene
 *     durations (audio-synced: scene.durationInFrames = audio seconds * fps).
 *   - Scenes are chained with <Sequence>; each scene's local frame is
 *     `useCurrentFrame()` inside its own sequence.
 */

export type Mood = "amberGlow" | "coldDark" | "paleMist";

/** One of the three palettes from the art direction spec. */
export interface MoodPalette {
  /** CSS color for the center radial glow (blencong lamp). */
  glow: string;
  /** CSS color the glow fades into (mid-field). */
  mid: string;
  /** CSS color of the outer vignette / deep background. */
  outer: string;
}

export const MOOD_PALETTES: Record<Mood, MoodPalette> = {
  amberGlow: {glow: "#E07A22", mid: "#5C240B", outer: "#0A0605"},
  coldDark: {glow: "#1E3254", mid: "#05080F", outer: "#03050A"},
  paleMist: {glow: "#D4C7B4", mid: "#4A4238", outer: "#2A2620"},
};

/** Silhouette fills (foreground / midground) — art direction rule. */
export const SILHOUETTE_FILLS = {
  foreground: "#080605",
  midground: "#1A110C",
} as const;

/** The visual anchor rule: 1–2 high-contrast white narrative focal points. */
export const ANCHOR_COLOR = "#F4F0E8";

/** Rim-light color for close-up overlapping silhouettes. */
export const RIM_LIGHT = "#F2994A";

export type CameraMove =
  | "pushIn" // slow scale 1.0 -> 1.08
  | "panLeft"
  | "panRight"
  | "parallax" // L2 0.3x, L3 1.0x, L5 1.6x
  | "static"; // never longer than 3s per spec; must pair with micro-animation

/** A single modular SVG rig in the asset library. */
export interface CharacterRig {
  id: string;
  /** Filesystem path (relative to /assets) to the modular SVG rig. */
  asset: string;
  /** Named groups expected inside the SVG, for Scene Composer targeting. */
  groups: {
    root: string;
    torso: string;
    head: string;
    armUpperL: string;
    armLowerL: string;
    armUpperR: string;
    armLowerR: string;
    legL: string;
    legR: string;
  };
  /** 1–2 white (#F4F0E8) narrative focal points on this character. */
  anchors: Array<"hair" | "shirt" | "book" | "eyes" | "prop">;
  /** Default scale of the rig inside the scene stage (px in stage space). */
  scale: number;
}

/** A prop/environment SVG asset on a layer. */
export interface PropAsset {
  id: string;
  asset: string;
  /** Fractional stage position (0..1 of width/height), pivot at asset base. */
  x: number;
  y: number;
  scale: number;
  /** Optional 2.5D parallax factor (0.3 = background-ish, 1.6 = foreground-ish). */
  parallax?: number;
}

/** A micro-animation loop applied to a layer element. */
export type MicroAnimation =
  | "flickerGlow" // lantern opacity/scale oscillation
  | "riseSmoke" // incense/steam rising
  | "swayCloth" // gentle hair/cloth sway
  | "dustMotes" // floating dust particles
  | "writeOn"; // stroke-dashoffset text reveal

/** Layer ids map 1:1 to the 5-layer Z-index stack. */
export type LayerId =
  | "L1_Backdrop"
  | "L2_Background"
  | "L3_Midground_Action"
  | "L4_VFX_Lighting"
  | "L5_Foreground_Framing";

export interface LayerSpec {
  /** SVG asset ids placed on this layer (from props/rigs list). */
  elements: string[];
  /** Gaussian blur in px for depth of field (L2: 2, L3: 0, L5: 6-12). */
  blur: number;
  /** Parallax scroll speed factor for 2.5D camera moves. */
  parallax: number;
  /** Optional micro-animations running on this layer. */
  micro?: MicroAnimation[];
}

/** The five canonical layers. Composer enforces this exact stack order. */
export interface LayerStack {
  L1_Backdrop: LayerSpec;
  L2_Background: LayerSpec;
  L3_Midground_Action: LayerSpec;
  L4_VFX_Lighting: LayerSpec;
  L5_Foreground_Framing: LayerSpec;
}

export interface SubtitleCue {
  /** Frame offset relative to scene start. */
  atFrame: number;
  text: string;
  /** Duration in frames the cue stays readable. */
  durationFrames: number;
}

export interface Scene {
  id: string;
  name: string;
  /** Optional explicit start frame; defaults to cumulative scene chaining. */
  startFrame?: number;
  /** Mood palette key driving the backdrop gradient. */
  mood: Mood;
  camera: CameraMove;
  /** Characters active in this scene (rig ids). */
  characters: string[];
  /** Props/environment elements active in this scene (asset ids). */
  elements: string[];
  /** The 5-layer stack composition for this scene. */
  layers: LayerStack;
  /**
   * Visual anchor cues: which character/element carries the white focal
   * point, and when it should be emphasized (e.g. book igniting, eyes
   * opening). Everything else stays dark silhouette.
   */
  anchors: Array<{
    characterId?: string;
    elementId?: string;
    kind: CharacterRig["anchors"][number] | "prop";
    fromFrame: number;
    toFrame: number;
  }>;
  /** Cinematography extras for this scene. */
  effects?: {
    /** Rack focus: blur transition from one layer to another. */
    rackFocus?: {fromLayer: LayerId; toLayer: LayerId; atFrame: number};
    /** Foreground wipe: black pillar sweeps across L5 to transition. */
    foregroundWipe?: {fromFrame: number; toFrame: number};
    /** VFX: volumetric light cones, cast shadows on walls. */
    lightCone?: {x: number; y: number; spreadDeg: number; intensity: number};
    castShadow?: {elementId: string; onWall: boolean};
  };
  /** Clean negative-space subtitle cues (bottom 10% in 16:9). */
  subtitles?: SubtitleCue[];
  /** Scene duration in frames (audio-synced). */
  durationInFrames: number;
}

export interface Storyboard {
  version: string;
  title: string;
  fps: number;
  /** Composition size: "1920x1080" long-form or "1080x1920" Shorts. */
  format: "1920x1080" | "1080x1920";
  /** The modular SVG asset library used by the scene composer. */
  assets: {
    characters: CharacterRig[];
    props: PropAsset[];
    environments: PropAsset[];
  };
  /** Audio track synced to the master timeline (voiceover). */
  audio?: {
    src: string;
    /** Frame at which audio starts (usually 0). */
    offsetFrames: number;
  };
  scenes: Scene[];
}
