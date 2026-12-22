import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";

// Keep installs outside the plugin, including when the marketplace cache is read-only.
export function loadCommander(): typeof import("commander") {
  const manifest = readFileSync(join(import.meta.dir, "package.json"));
  const lock = readFileSync(join(import.meta.dir, "bun.lock"));
  const key = createHash("sha256").update(manifest).update("\0").update(lock).digest("hex");
  const root = resolve(process.env.CODEX_HOME || join(homedir(), ".codex"), "cache", "pstack", "watch-pr");
  const target = join(root, key);
  const library = join("node_modules", "commander");
  const ready = (dir: string) => existsSync(join(dir, library, "index.js"));
  if (!ready(target)) {
    mkdirSync(root, { recursive: true });
    const staging = mkdtempSync(join(root, ".install-"));
    try {
      writeFileSync(join(staging, "package.json"), manifest);
      writeFileSync(join(staging, "bun.lock"), lock);
      const result = Bun.spawnSync(
        [process.execPath, "install", "--production", "--ignore-scripts", "--frozen-lockfile"],
        { cwd: staging }
      );
      if (result.exitCode !== 0 || !ready(staging)) {
        process.stderr.write(result.stderr);
        throw new Error("Cannot install the locked watch-pr dependencies");
      }
      try {
        renameSync(staging, target);
      } catch (error) {
        if (!ready(target)) throw error; // Another watcher may have published first.
      }
    } finally {
      rmSync(staging, { recursive: true, force: true });
    }
  }
  return createRequire(import.meta.url)(join(target, library));
}
