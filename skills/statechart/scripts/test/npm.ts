import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export const installNpm = (dir: string, ...packages: string[]) => {
  const args = [
    "install",
    "--prefix",
    dir,
    "--no-audit",
    "--no-fund",
    "--save-exact",
    ...packages,
  ];
  if (process.platform === "win32") {
    const npmCli = path.join(
      path.dirname(process.execPath),
      "node_modules",
      "npm",
      "bin",
      "npm-cli.js",
    );
    if (!fs.existsSync(npmCli))
      throw new Error(`npm-cli.js not found at ${npmCli}; cannot install ${packages.join(", ")}`);
    execFileSync(process.execPath, [npmCli, ...args], { stdio: ["ignore", "pipe", "pipe"] });
    return;
  }
  execFileSync("npm", args, { stdio: ["ignore", "pipe", "pipe"] });
};
