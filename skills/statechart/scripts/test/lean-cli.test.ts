import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { once } from "node:events";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { setTimeout as sleep } from "node:timers/promises";
import { fileURLToPath, pathToFileURL } from "node:url";
import { extractFacts } from "../lean/run.ts";

const here = path.dirname(fileURLToPath(import.meta.url));
const corpus = path.join(here, "lean-corpus");
const entryTs = path.join(here, "../statechart.ts");
const launcher = path.join(here, "../statechart");
const windows = process.platform === "win32";
const read = (file: string) => fs.readFileSync(file, "utf8");

// Windows refuses symlinks without a privilege; a junction is also a broken link.
function makeBrokenLink(target: string, link: string) {
  try {
    fs.symlinkSync(target, link);
  } catch (error) {
    if (!windows) throw error;
    fs.symlinkSync(target, link, "junction");
  }
}

// Windows cannot deliver SIGINT or SIGTERM to a Node child with child.kill(), which
// terminates it immediately. A preload listener raises the same process signal when
// the test sends a byte on stdin.
const WINDOWS_SIGNAL_HOOK = `
const path = require("node:path");
if (path.basename(process.argv[1] ?? "") === "statechart.ts") {
  const signal = process.env.STATECHART_TEST_STOP_SIGNAL;
  if (signal) {
    process.stdin.resume();
    process.stdin.once("data", () => process.emit(signal, signal));
  }
}
`;

function runCli(input: {
  args: string[];
  env?: NodeJS.ProcessEnv;
  command?: string[];
  cwd?: string;
}) {
  const [file, ...prefix] = input.command ?? [process.execPath, entryTs];
  return spawnSync(file, [...prefix, ...input.args], {
    encoding: "utf8",
    cwd: input.cwd,
    env: { ...process.env, ...input.env },
  });
}

function checkDefaultDispatch(command?: string[]) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-launcher-"));
  try {
    const leanPath = path.join(tmp, "Clean.lean");
    fs.writeFileSync(leanPath, "");
    const r = runCli({
      command,
      args: [leanPath, "Clean.main"],
      env: { STATECHART_LEAN_REPLAY: path.join(corpus, "Clean") },
    });
    assert.equal(r.stderr, "");
    assert.equal(r.status, 0);
    const defaultOut = path.join(tmp, "main-proof");
    assert.deepEqual(fs.readdirSync(defaultOut).sort(), [
      "facts.json",
      "lemmas.mmd",
      "proof.mmd",
      "report.md",
    ]);

    const mismatch = runCli({
      args: [path.join(tmp, "Other.lean"), "wrong_thm", "--out", path.join(tmp, "bad-replay")],
      env: { STATECHART_LEAN_REPLAY: path.join(corpus, "Clean") },
    });
    assert.equal(mismatch.status, 2);
    assert.match(mismatch.stderr, /do not match requested/);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

for (const name of fs.readdirSync(corpus).sort()) {
  const dir = path.join(corpus, name);
  if (!fs.statSync(dir).isDirectory()) continue;

  test(`lean corpus replay: ${name} matches golden report, charts, and exit code`, () => {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-cli-"));
    try {
      const out = path.join(tmp, "out");
      const r = runCli({
        args: [path.join(dir, `${name}.lean`), "main", "--out", out],
        env: { STATECHART_LEAN_REPLAY: dir },
      });
      const expectedExit = Number(read(path.join(dir, "expected.exit")).trim());
      assert.equal(r.stderr, "");
      assert.equal(r.status, expectedExit);
      assert.equal(read(path.join(out, "report.md")), read(path.join(dir, "report.md")));
      assert.equal(read(path.join(out, "lemmas.mmd")), read(path.join(dir, "lemmas.mmd")));
      assert.equal(read(path.join(out, "facts.json")), read(path.join(dir, "facts.json")));
      const expectedProof = path.join(dir, "proof.mmd");
      if (fs.existsSync(expectedProof)) {
        const proofText = read(path.join(out, "proof.mmd"));
        assert.equal(proofText, read(expectedProof));
        if (expectedExit === 1) {
          assert.match(
            proofText,
            /^ {2}class b\d+ (?:sorry|error|open|restsOn)$/m,
            `${name}: exit 1 proof.mmd must carry at least one marked block`,
          );
        }
      } else {
        assert.equal(fs.existsSync(path.join(out, "proof.mmd")), false);
      }
      assert.ok(r.stdout.includes(`Wrote ${out}`));
    } finally {
      fs.rmSync(tmp, { recursive: true, force: true });
    }
  });
}

test(
  "POSIX launcher dispatches .lean files and writes default <short-name>-proof folder",
  { skip: windows && "POSIX sh launcher; Windows runs the native node entry below" },
  () => {
    // The launcher is a POSIX sh script committed without an executable bit.
    checkDefaultDispatch(["sh", launcher]);
  },
);

test(
  "Windows native node entry dispatches .lean files and writes default <short-name>-proof folder",
  { skip: !windows && "Windows native entry check" },
  () => {
    checkDefaultDispatch();
  },
);

test("lean CLI rejects bad arguments, TLA-only flags, and unsupported lean-toolchain pins with exit 2", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-err-"));
  try {
    const leanPath = path.join(tmp, "Bad.lean");
    fs.writeFileSync(leanPath, "theorem t : True := trivial\n");

    const noThm = runCli({ args: [leanPath] });
    assert.equal(noThm.status, 2);
    assert.match(noThm.stderr, /Give FILE\.lean and THEOREM\.[\s\S]*Usage:/);

    const extraArg = runCli({ args: [leanPath, "a", "b"] });
    assert.equal(extraArg.status, 2);
    assert.match(extraArg.stderr, /Give FILE\.lean and THEOREM\./);

    const withConfig = runCli({ args: [leanPath, "t", "--config", "x.cfg"] });
    assert.equal(withConfig.status, 2);
    assert.match(withConfig.stderr, /--config applies only to TLA\+ specs\./);

    const missingView = runCli({ args: [leanPath, "t", "--view", path.join(tmp, "missing.mjs")] });
    assert.equal(missingView.status, 2);
    assert.match(missingView.stderr, /Cannot find the view file/);

    const tlaWithTactics = runCli({ args: [path.join(tmp, "Spec.tla"), "--tactics"] });
    assert.equal(tlaWithTactics.status, 2);
    assert.match(tlaWithTactics.stderr, /--tactics applies only to Lean files\./);

    const missing = runCli({ args: [path.join(tmp, "Nope.lean"), "t"] });
    assert.equal(missing.status, 2);
    assert.match(missing.stderr, /Cannot find Lean file/);

    fs.writeFileSync(path.join(tmp, "lean-toolchain"), "leanprover/lean4:v4.32.2\n");
    const badPin = runCli({ args: [leanPath, "t", "--out", path.join(tmp, "out")] });
    assert.equal(badPin.status, 2);
    assert.match(badPin.stderr, /Unsupported Lean toolchain v4\.32\.2/);
    assert.equal(fs.existsSync(path.join(tmp, "out")), false);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test("lean CLI enforces --out safety for non-empty dir, existing file, broken link, and empty dir", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-out-"));
  try {
    const leanPath = path.join(tmp, "Clean.lean");
    fs.writeFileSync(leanPath, "");
    const replay = { STATECHART_LEAN_REPLAY: path.join(corpus, "Clean") };

    const nonEmpty = path.join(tmp, "nonempty");
    fs.mkdirSync(nonEmpty);
    fs.writeFileSync(path.join(nonEmpty, "keep.txt"), "safe");
    const rNonEmpty = runCli({ args: [leanPath, "main", "--out", nonEmpty], env: replay });
    assert.equal(rNonEmpty.status, 2);
    assert.match(rNonEmpty.stderr, /is not empty\. It has keep\.txt\./);
    assert.equal(read(path.join(nonEmpty, "keep.txt")), "safe");

    const fileOut = path.join(tmp, "fileout");
    fs.writeFileSync(fileOut, "keep");
    const rFile = runCli({ args: [leanPath, "main", "--out", fileOut], env: replay });
    assert.equal(rFile.status, 2);
    assert.match(rFile.stderr, /cannot be the output folder/);

    const brokenLink = path.join(tmp, "broken");
    makeBrokenLink(path.join(tmp, "missing-target"), brokenLink);
    const rLink = runCli({ args: [leanPath, "main", "--out", brokenLink], env: replay });
    assert.equal(rLink.status, 2);
    assert.match(rLink.stderr, /broken link/);

    const emptyDir = path.join(tmp, "empty");
    fs.mkdirSync(emptyDir);
    const rEmpty = runCli({ args: [leanPath, "main", "--out", emptyDir], env: replay });
    assert.equal(rEmpty.status, 0);
    assert.ok(fs.existsSync(path.join(emptyDir, "lemmas.mmd")));
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

for (const [sig, expectedCode] of [
  ["SIGINT", 130],
  ["SIGTERM", 143],
] as const) {
  test(`lean CLI cleans up child group and writes nothing on ${sig} (exit ${expectedCode})`, async () => {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-sig-"));
    try {
      const leanPath = path.join(tmp, "Slow.lean");
      fs.writeFileSync(leanPath, "theorem t : True := trivial\n");
      const marker = path.join(tmp, "started.pid");
      const fakeExtractor = path.join(tmp, "slow-extract.mjs");
      fs.writeFileSync(
        fakeExtractor,
        `import fs from "node:fs";\nfs.writeFileSync(${JSON.stringify(marker)}, String(process.pid));\nsetInterval(() => {}, 1000);\n`,
      );
      const out = path.join(tmp, "out");
      const stopHook = path.join(tmp, "stop-on-signal.cjs");
      const env: NodeJS.ProcessEnv = {
        ...process.env,
        STATECHART_LEAN_EXTRACT_CMD: fakeExtractor,
      };
      const cliArgs = [entryTs, leanPath, "t", "--out", out];
      if (windows) {
        fs.writeFileSync(stopHook, WINDOWS_SIGNAL_HOOK);
        env.STATECHART_TEST_STOP_SIGNAL = sig;
      }
      const child = spawn(
        process.execPath,
        windows ? ["--require", stopHook, ...cliArgs] : cliArgs,
        {
          stdio: [windows ? "pipe" : "ignore", "pipe", "pipe"],
          env,
        },
      );
      const exited = once(child, "exit");

      assert.ok(child.stderr);
      const stderr = child.stderr;
      const stderrChunks: string[] = [];
      stderr.setEncoding("utf8");
      stderr.on("data", (chunk: string) => stderrChunks.push(chunk));

      for (let i = 0; i < 100 && !fs.existsSync(marker); i++) await sleep(50);
      if (!fs.existsSync(marker)) {
        if (windows) {
          if (child.pid !== undefined) {
            spawnSync("taskkill", ["/pid", String(child.pid), "/t", "/f"], { stdio: "ignore" });
          }
        } else {
          child.kill(sig);
        }
        await exited;
      }
      assert.ok(fs.existsSync(marker), "extractor did not start in time");
      const childPid = Number(read(marker).trim());

      if (windows) child.stdin?.end("stop\n");
      else child.kill(sig);
      const [code] = await exited;
      assert.equal(code, expectedCode);
      assert.match(stderrChunks.join(""), new RegExp(`${sig} stopped the check`));
      assert.equal(fs.existsSync(out), false);
      const leftovers = fs.readdirSync(tmp).filter((f) => f.includes(".statechart-"));
      assert.deepEqual(leftovers, []);

      let alive = true;
      try {
        process.kill(childPid, 0);
      } catch {
        alive = false;
      }
      assert.equal(alive, false, "extractor process survived signal cleanup");
    } finally {
      fs.rmSync(tmp, { recursive: true, force: true });
    }
  });
}

test("LEAN_SYSROOT rejects mismatched Lean versions before running Extract.lean", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-sysroot-"));
  try {
    const binDir = path.join(tmp, "fake-sysroot", "bin");
    fs.mkdirSync(binDir, { recursive: true });
    // Production checks bin/lean.exe on Windows and bin/lean elsewhere.
    const leanBin = path.join(binDir, windows ? "lean.exe" : "lean");
    const lakeBin = path.join(binDir, windows ? "lake.exe" : "lake");
    // Only existence matters; the preload below redirects spawn() to the text script.
    fs.writeFileSync(leanBin, "");
    fs.writeFileSync(lakeBin, "");
    const fakeLeanScript = path.join(tmp, "fake-lean.mjs");
    fs.writeFileSync(
      fakeLeanScript,
      'console.log("Lean (version 4.32.2, x86_64-unknown-linux-gnu, Release)");\n',
    );
    const redirect = path.join(tmp, "redirect-lean.mjs");
    fs.writeFileSync(
      redirect,
      [
        'import childProcess from "node:child_process";',
        'import { syncBuiltinESMExports } from "node:module";',
        'import path from "node:path";',
        "",
        "const fakeLean = process.env.STATECHART_TEST_FAKE_LEAN;",
        "const fakeScript = process.env.STATECHART_TEST_FAKE_LEAN_SCRIPT;",
        "const realSpawn = childProcess.spawn;",
        "childProcess.spawn = function (file, args, options) {",
        "  if (",
        "    fakeLean &&",
        "    fakeScript &&",
        "    path.resolve(String(file)) === path.resolve(fakeLean)",
        "  ) {",
        "    return realSpawn.call(childProcess, process.execPath, [fakeScript, ...(args ?? [])], options);",
        "  }",
        "  return realSpawn.call(childProcess, file, args, options);",
        "};",
        "syncBuiltinESMExports();",
        "",
      ].join("\n"),
    );
    const leanFile = path.join(tmp, "T.lean");
    fs.writeFileSync(leanFile, "theorem t : True := trivial\n");
    const r = runCli({
      command: [process.execPath, "--import", pathToFileURL(redirect).href, entryTs],
      args: [leanFile, "t", "--out", path.join(tmp, "out")],
      env: {
        LEAN_SYSROOT: path.join(tmp, "fake-sysroot"),
        STATECHART_TEST_FAKE_LEAN: leanBin,
        STATECHART_TEST_FAKE_LEAN_SCRIPT: fakeLeanScript,
      },
    });
    assert.equal(r.status, 2);
    assert.match(r.stderr, /is Lean v4\.32\.2, but statechart requires v4\.34\.1/);
    assert.equal(fs.existsSync(path.join(tmp, "out")), false);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test("extractFacts AbortSignal kills spawned child process", async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-abort-"));
  const prevCmd = process.env.STATECHART_LEAN_EXTRACT_CMD;
  const prevReplay = process.env.STATECHART_LEAN_REPLAY;
  try {
    const leanPath = path.join(tmp, "Slow.lean");
    fs.writeFileSync(leanPath, "theorem t : True := trivial\n");
    const marker = path.join(tmp, "pid");
    const fakeExtractor = path.join(tmp, "slow.mjs");
    fs.writeFileSync(
      fakeExtractor,
      `import fs from "node:fs";\nfs.writeFileSync(${JSON.stringify(marker)}, String(process.pid));\nsetInterval(() => {}, 1000);\n`,
    );
    process.env.STATECHART_LEAN_EXTRACT_CMD = fakeExtractor;
    delete process.env.STATECHART_LEAN_REPLAY;

    const ac = new AbortController();
    const pending = extractFacts({ file: leanPath, theorem: "t", signal: ac.signal });
    for (let i = 0; i < 100 && !fs.existsSync(marker); i++) await sleep(50);
    assert.ok(fs.existsSync(marker), "child did not start");
    const pid = Number(read(marker).trim());
    ac.abort();
    await assert.rejects(pending);

    let alive = true;
    try {
      process.kill(pid, 0);
    } catch {
      alive = false;
    }
    assert.equal(alive, false, "aborted child survived");
  } finally {
    if (prevCmd === undefined) delete process.env.STATECHART_LEAN_EXTRACT_CMD;
    else process.env.STATECHART_LEAN_EXTRACT_CMD = prevCmd;
    if (prevReplay === undefined) delete process.env.STATECHART_LEAN_REPLAY;
    else process.env.STATECHART_LEAN_REPLAY = prevReplay;
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test("lean CLI supports --tactics and --view and exits 2 when a view tries to hide sorry", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-lean-view-cli-"));
  try {
    const cleanLean = path.join(corpus, "Clean", "Clean.lean");
    const tacticsOut = path.join(tmp, "tactics");
    const rTactics = runCli({
      args: [cleanLean, "main", "--tactics", "--out", tacticsOut],
      env: { STATECHART_LEAN_REPLAY: path.join(corpus, "Clean") },
    });
    assert.equal(rTactics.stderr, "");
    assert.equal(rTactics.status, 0);
    assert.match(read(path.join(tacticsOut, "proof.mmd")), /induction n with/);

    const viewFile = path.join(tmp, "view.mjs");
    fs.writeFileSync(
      viewFile,
      [
        'export const title = { lemmas: "Doubling is always even", proof: "Proof by induction" };',
        'export const lemma = (info) => (info.shortName === "double_zero" ? null : { label: `Plain ${info.shortName}`, group: "Core facts" });',
        'export const branch = (info) => (info.isRoot ? "Every double is even" : { label: `Branch ${info.caseTag ?? info.id}` });',
        'export const caseLabel = (tag) => (tag === "zero" ? "Start at zero" : undefined);',
      ].join("\n"),
    );
    const viewOut = path.join(tmp, "viewed");
    const rView = runCli({
      args: [cleanLean, "main", "--view", viewFile, "--out", viewOut],
      env: { STATECHART_LEAN_REPLAY: path.join(corpus, "Clean") },
    });
    assert.equal(rView.stderr, "");
    assert.equal(rView.status, 0);
    const lemmasMmd = read(path.join(viewOut, "lemmas.mmd"));
    const proofMmd = read(path.join(viewOut, "proof.mmd"));
    assert.match(lemmasMmd, /title: "Doubling is always even"/);
    assert.match(lemmasMmd, /Core facts/);
    assert.match(lemmasMmd, /Plain main/);
    assert.doesNotMatch(lemmasMmd, /double_zero/);
    assert.match(proofMmd, /title: "Proof by induction"/);
    assert.match(proofMmd, /Every double is even/);
    assert.match(proofMmd, /Start at zero/);

    const badView = path.join(tmp, "bad-view.mjs");
    fs.writeFileSync(
      badView,
      'export const lemma = (info) => (info.shortName === "bad_helper" ? null : undefined);\n',
    );
    const badOut = path.join(tmp, "bad-out");
    const rBad = runCli({
      args: [
        path.join(corpus, "WithSorry", "WithSorry.lean"),
        "main",
        "--view",
        badView,
        "--out",
        badOut,
      ],
      env: { STATECHART_LEAN_REPLAY: path.join(corpus, "WithSorry") },
    });
    assert.equal(rBad.status, 2);
    assert.match(rBad.stderr, /tried to hide .*bad_helper.*unproven gap \(sorry\)/);
    assert.equal(fs.existsSync(badOut), false);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});
