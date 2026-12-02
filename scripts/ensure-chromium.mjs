#!/usr/bin/env node
/**
 * ENSURE CHROMIUM — prepares @sparticuz/chromium (installed from npm) for
 * headless rendering on this Linux environment:
 *
 *   1. Extracts the Chromium binary  -> /tmp/chromium        (chromium.br)
 *   2. Extracts the fonts            -> /tmp/fonts           (fonts.tar.br)
 *   3. Extracts swiftshader (GPU)    -> /tmp/swiftshader     (swiftshader.tar.br)
 *   4. Extracts the bundled libs     -> /tmp/al2023/lib      (al2023.tar.br)
 *      — the npm package ships these libs; on AmazonLinux2023 they are
 *        auto-extracted, on other Linux distros we extract them here so the
 *        binary can find libnspr4/libnss3/etc. via LD_LIBRARY_PATH.
 *
 * All archives come from node_modules/@sparticuz/chromium/bin (the npm
 * package). Idempotent: skips anything already extracted.
 *
 * remotion.config.ts reads /tmp/chromium and sets the env vars.
 */
import chromium, {inflate} from "@sparticuz/chromium";
import {existsSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";

const binDir = join(
  new URL("../node_modules/@sparticuz/chromium/bin/", import.meta.url).pathname,
);

// 1-3: chromium binary + fonts + swiftshader (package default extraction)
const executable = await chromium.executablePath();
console.log(`chromium binary : ${executable}`);

// 4: bundled shared libraries (al2023.tar.br) — extract manually so
//    LD_LIBRARY_PATH can point at them on non-AL2023 distros.
const libDir = join(tmpdir(), "al2023", "lib");
if (!existsSync(libDir)) {
  console.log("Extracting bundled libs (al2023.tar.br) to /tmp/al2023 ...");
  await inflate(join(binDir, "al2023.tar.br"));
  console.log(`libs extracted  : ${libDir}`);
} else {
  console.log(`libs already present: ${libDir}`);
}

console.log(`EXECUTABLE=${executable}`);
console.log(`LIB_DIR=${libDir}`);
