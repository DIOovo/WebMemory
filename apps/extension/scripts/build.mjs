import { copyFileSync, cpSync, mkdirSync, rmSync } from "node:fs";
import { dirname } from "node:path";
import * as esbuild from "esbuild";

rmSync("dist", { recursive: true, force: true });

await esbuild.build({
  entryPoints: {
    content: "src/content.ts",
    "popup/popup": "src/popup/popup.ts"
  },
  outdir: "dist",
  bundle: true,
  format: "iife",
  target: "es2022",
  sourcemap: false
});

await esbuild.build({
  entryPoints: {
    background: "src/background.ts"
  },
  outdir: "dist",
  bundle: true,
  format: "esm",
  target: "es2022",
  sourcemap: false
});

const files = [
  ["manifest.json", "dist/manifest.json"],
  ["src/popup/popup.html", "dist/popup/popup.html"],
  ["src/popup/popup.css", "dist/popup/popup.css"]
];

for (const [from, to] of files) {
  mkdirSync(dirname(to), { recursive: true });
  copyFileSync(from, to);
}

try {
  cpSync("assets", "dist/assets", { recursive: true });
} catch {
  mkdirSync("dist/assets", { recursive: true });
}
