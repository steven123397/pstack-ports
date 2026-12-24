// Loaded through NODE_OPTIONS=--import into statechart's child processes.
// TLC is launched through JAVA, which tests point at a Node script. POSIX
// checkouts have no execute bit on those scripts, and Windows cannot spawn a
// shebang script directly, so run them with this Node instead of a shell.
import childProcess from "node:child_process";
import { syncBuiltinESMExports } from "node:module";

const SCRIPT = /\.(?:ts|mjs)$/i;
const originalSpawn = childProcess.spawn;

childProcess.spawn = function (file, args, options) {
  if (typeof file !== "string" || file !== process.env.JAVA || !SCRIPT.test(file))
    return originalSpawn.apply(this, arguments);
  const command = Array.isArray(args) ? args : [];
  const childOptions = Array.isArray(args) ? options : args;
  return originalSpawn.call(this, process.execPath, [file, ...command], childOptions);
};

syncBuiltinESMExports();
