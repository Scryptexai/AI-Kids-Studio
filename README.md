# Wayang Shadow Studio — 2D Silhouette Puppet Animation Pipeline

A Remotion (React + TypeScript + SVG) pipeline for 2D *Wayang/Kelir* shadow-puppet
animation: modular SVG rigs, 2.5D layered compositing, dramatic lamp lighting, and
procedural puppet motion — no frame-by-frame hand-drawn animation.

## Tech Stack

| Layer | Choice |
|---|---|
| Render engine | **Remotion 4** (headless browser → FFmpeg) |
| Language | TypeScript + React 18 |
| Assets | Modular SVG rigs with named `<g>` groups + explicit `transform-origin` pivots |
| Output | H.264 MP4, 30 fps, `1920x1080` (long-form) / `1080x1920` (Shorts) |

## Quick Start

```bash
npm install
node scripts/ensure-chromium.mjs   # extract @sparticuz/chromium (from npm) to /tmp
npm run dev                        # Remotion Studio (live preview, port 3100)
npm run validate:storyboard        # validate storyboard.json against the schema
npm run render                     # headless render → out/wayang-studio.mp4
npm run still                      # render a single PNG frame → out/test-frame.png
```

### Headless browser: @sparticuz/chromium

Rendering uses **@sparticuz/chromium** (installed from npm) instead of a
system Chrome. `scripts/ensure-chromium.mjs` extracts the npm package's
bundled assets to their runtime paths:

| npm package file | Extracted to | Purpose |
|---|---|---|
| `bin/chromium.br` | `/tmp/chromium` | the Chromium 158 binary |
| `bin/fonts.tar.br` | `/tmp/fonts` | fonts (`FONTCONFIG_PATH`) |
| `bin/swiftshader.tar.br` | `/tmp/swiftshader` | software GPU fallback |
| `bin/al2023.tar.br` | `/tmp/al2023/lib` | bundled shared libs (`LD_LIBRARY_PATH`) |

`remotion.config.ts` points Remotion at `/tmp/chromium`
(`Config.setBrowserExecutable`); the `render`/`still` npm scripts set
`LD_LIBRARY_PATH=/tmp/al2023/lib` so the binary finds its bundled libs on
non-Amazon-Linux distros. Assets in `public/` are referenced with
`staticFile()` (required by Remotion for both Studio and headless renders).

## Folder Structure

```
AI-Kids-Studio/
├── remotion.config.ts          # H.264, 30fps, entry point, JPEG frames
├── package.json
├── tsconfig.json
├── storyboard/
│   └── storyboard.json         # ← the story: scenes, layers, camera, anchors (v1 schema)
├── scripts/
│   └── validate-storyboard.mjs # schema + asset-reference + art-direction linter
├── assets/
│   ├── rigs/
│   │   └── lantern-bearer.svg  # modular puppet rig (named groups, pivots)
│   ├── props/
│   │   ├── blencong-lantern.svg
│   │   └── incense-stick.svg
│   └── env/
│       ├── night-village.svg
│       ├── temple-gate.svg
│       └── foreground-branch.svg
├── src/
│   ├── index.tsx               # registerRoot entry
│   ├── WayangStudio.tsx        # root Composition + per-scene <Sequence> chaining
│   ├── types/
│   │   └── storyboard.ts       # ← THE SCHEMA (typed) + palettes + constants
│   ├── utils/
│   │   ├── motion.ts           # cubic-bezier(0.4,0,0.2,1), breathing/sway/walk/flicker
│   │   └── storyboard.ts       # loader, durations, asset/mood resolvers
│   ├── rigs/
│   │   ├── LanternBearerRig.tsx  # animated puppet (React mirror of the SVG rig)
│   │   └── RimLightOverlay.tsx   # warm 1-2px rim glow on overlapping silhouettes
│   ├── layers/                 # the 5-layer Z-stack
│   │   ├── BackdropLayer.tsx       # L1: lamp glow + cloth grain (feTurbulence)
│   │   ├── BackgroundLayer.tsx     # L2: distant silhouettes, 2px blur, 0.3x parallax
│   │   ├── MidgroundLayer.tsx      # L3: sharp characters/props, push-in 1.0→1.08
│   │   ├── VfxLightingLayer.tsx    # L4: light cones, rising smoke, dust, cast shadow
│   │   └── ForegroundLayer.tsx     # L5: heavy-blur framing, 1.6x parallax, wipe
│   └── components/
│       ├── SceneComposer.tsx   # assembles the 5 layers for one scene
│       └── Subtitles.tsx       # clean negative-space subtitle band
├── audio/                      # voiceover track (synced to timeline)
└── out/                        # rendered MP4 / stills
```

## Storyboard Schema (v1)

`src/types/storyboard.ts` is the single source of truth; `storyboard/storyboard.json`
is the data. Key contracts:

- **`mood`** → `amberGlow` | `coldDark` | `paleMist` (drives the L1 radial gradient).
- **`camera`** → `pushIn` | `panLeft` | `panRight` | `parallax` | `static`
  (no static frame > 3s — enforced by always pairing with micro-animation).
- **`layers`** — the fixed 5-layer stack, each with `elements[]`, `blur` (px),
  `parallax` (0.3 / 1.0 / 1.6), and optional `micro[]` loops
  (`flickerGlow`, `riseSmoke`, `swayCloth`, `dustMotes`, `writeOn`).
- **`anchors`** — the *visual anchor rule*: 1–2 `#F4F0E8` white focal points per
  character (`hair` | `shirt` | `book` | `eyes` | `prop`), with frame windows.
- **`effects`** — `rackFocus` (blur transition between layers), `foregroundWipe`
  (black pillar sweep on L5), `lightCone` (volumetric trapezoid), `castShadow`.
- **`subtitles`** — frame-synced cues, rendered in the bottom 10% (16:9) safe zone.
- **`durationInFrames`** — audio-synced; the master timeline is the sum of scenes.

## Visual Rules Enforced

- Silhouette fills: `#080605` (foreground) / `#1A110C` (midground).
- Rim lighting `#F2994A` @ 30–50% opacity, 1–2px, on overlapping close-ups.
- All motion uses `cubic-bezier(0.4, 0, 0.2, 1)`; slow, deliberate, stiff — no bounce.
- Camera never static > 3s: continuous push-in / pan / parallax + micro-loops.
