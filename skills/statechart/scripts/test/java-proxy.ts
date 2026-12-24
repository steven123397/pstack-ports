import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));

/** NODE_OPTIONS entry that installs ./java-proxy.mjs in a spawned Node process. */
export const JAVA_PROXY_IMPORT = `--import=${pathToFileURL(path.join(here, "java-proxy.mjs")).href}`;

/** Adds the Java script proxy to a child process environment without touching process.env. */
export const withJavaProxy = (env: NodeJS.ProcessEnv): NodeJS.ProcessEnv => ({
  ...env,
  NODE_OPTIONS: [env.NODE_OPTIONS, JAVA_PROXY_IMPORT].filter(Boolean).join(" "),
});
