import {Config} from "@remotion/cli/config";
import {existsSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";

// Render targets: H.264 MP4, 30fps, 1920x1080 (long-form) / 1080x1920 (Shorts).
Config.setEntryPoint("src/index.tsx");
Config.setCodec("h264");
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setConcurrency(2);

// ---- Headless browser: @sparticuz/chromium (from npm) ----
// Binary extracted by `node scripts/ensure-chromium.mjs` to /tmp/chromium;
// bundled libs live in /tmp/al2023/lib (LD_LIBRARY_PATH, set in npm scripts).
const chromiumPath = join(tmpdir(), "chromium");
if (existsSync(chromiumPath)) {
  Config.setBrowserExecutable(chromiumPath);
} else {
  console.warn(
    `[remotion.config] Chromium not found at ${chromiumPath}.\n` +
      "Run `node scripts/ensure-chromium.mjs` first to extract it from the npm package.",
  );
}
