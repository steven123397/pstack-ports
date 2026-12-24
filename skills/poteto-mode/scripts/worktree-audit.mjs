import { spawnSync } from 'node:child_process';
import { lstatSync, readdirSync, realpathSync } from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';

process.env.GIT_OPTIONAL_LOCKS = '0';
process.env.GIT_NO_LAZY_FETCH = '1';

const usage = `Usage: worktree-audit.sh [-b|--base <ref>] [--pr] [repo-path]
Read-only inventory. Uses local origin/HEAD, origin/main or origin/master by default.
--pr queries the hosting service for branch hints. No fetch, cleanup or transcript scan.
Size is logical bytes, age is days since HEAD. A bucket is never deletion approval.`;

function run(cwd, command, ...args) {
  return spawnSync(command, args, {
    cwd, encoding: 'utf8', windowsHide: true, maxBuffer: 32 * 1024 * 1024,
    stdio: ['ignore', 'pipe', 'pipe'],
  });
}

function git(cwd, ...args) {
  const result = run(cwd, 'git', ...args);
  return result.status === 0 ? result.stdout.replace(/\r?\n$/, '') : null;
}

function json(cwd, command, ...args) {
  const result = run(cwd, command, ...args);
  if (result.status !== 0) return null;
  try { return JSON.parse(result.stdout); } catch { return null; }
}

function key(dir) {
  const normalized = path.resolve(dir);
  return process.platform === 'win32' ? normalized.toLowerCase() : normalized;
}

function sizeOf(dir) {
  let size = 0;
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) size += sizeOf(file);
    else if (entry.isFile()) size += lstatSync(file).size;
  }
  return size;
}

function inventory(repo) {
  const nul = git(repo, 'worktree', 'list', '--porcelain', '-z');
  const raw = nul ?? git(repo, 'worktree', 'list', '--porcelain');
  if (!raw) throw new Error(`Cannot list Git worktrees: ${repo}`);
  const sep = nul === null ? '\n' : '\0';
  const rows = new Map();
  for (const record of raw.split(sep + sep).filter(Boolean)) {
    const [first, ...fields] = record.split(sep);
    if (!first.startsWith('worktree ') ||
        (nul === null && fields.some(f => f && !/^(HEAD |branch |bare$|detached$|locked( |$)|prunable( |$))/.test(f)))) {
      throw new Error('Ambiguous worktree record; use Git with worktree list -z support.');
    }
    const dir = first.slice('worktree '.length);
    const row = { dir, kind: 'git', hold: rows.size ? null : 'main' };
    if (fields.includes('bare')) row.hold = 'bare';
    if (fields.some(f => /^(locked|prunable)( |$)/.test(f))) row.hold = 'locked-or-stale';
    rows.set(key(dir), row);
  }
  const roots = new Set(rows.keys());
  const current = git(repo, 'rev-parse', '--show-toplevel');
  if (current && rows.has(key(current))) {
    const row = rows.get(key(current));
    if (!row.hold || row.hold === 'main') row.hold = 'current';
  }
  const managed = json(repo, 'omp', 'worktree', 'list', '--json');
  if (!Array.isArray(managed)) console.error('warn: OMP inventory unavailable; session use unknown');
  else for (const entry of managed) {
    const existing = rows.get(key(entry.path));
    if (!existing && (!entry.parentRepo || !roots.has(key(entry.parentRepo)))) continue;
    const row = existing ?? { dir: entry.path, kind: entry.kind };
    row.hold ??= entry.orphanReason ? 'verify-session' : 'omp-live';
    rows.set(key(entry.path), row);
  }
  const mounts = json(current ?? repo, 'ovnfs', '--json', 'ls', '.')?.checkouts;
  if (!Array.isArray(mounts)) console.error('warn: ovnfs inventory unavailable; check separately');
  else for (const mount of mounts) {
    const row = rows.get(key(mount.path)) ?? { dir: mount.path };
    row.kind = 'ovnfs';
    row.hold ??= mount.dirty ? 'mount-changed' : 'verify-session';
    row.session = mount.session;
    row.name = mount.name;
    rows.set(key(row.dir), row);
  }
  return [...rows.values()];
}

function inspect(repo, row, base, prs) {
  const { dir } = row;
  // A mount may be in use by a running agent. Do not traverse it for size or status.
  if (row.kind !== 'git' || ['bare', 'locked-or-stale', 'omp-live', 'main'].includes(row.hold)) return;
  const root = git(dir, 'rev-parse', '--show-toplevel');
  if (!root || key(root) !== key(dir)) { row.hold = 'unreadable'; return; }
  const status = git(dir, 'status', '--porcelain=v1', '-z', '--no-renames', '--untracked-files=all');
  if (status === null) { row.hold = 'unreadable'; return; }
  let wip = 0, scratch = 0;
  for (const line of status.split('\0')) {
    if (line.startsWith('??')) scratch++;
    else if (line) wip++;
  }
  row.dirty = [wip && `wip:${wip}`, scratch && `scratch:${scratch}`].filter(Boolean).join(',') || 'clean';
  const head = git(dir, 'rev-parse', '--verify', 'HEAD');
  if (!head) { row.hold = 'unknown-head'; return; }
  const ts = git(dir, 'log', '-1', '--format=%ct', head);
  if (ts) row.age = `${Math.floor((Date.now() / 1000 - Number(ts)) / 86400)}d`;
  const merged = run(repo, 'git', 'merge-base', '--is-ancestor', head, base).status;
  if (merged === 0 || merged === 1) row.merged = merged === 0 ? 'YES' : 'no';
  const branch = git(dir, 'symbolic-ref', '--quiet', '--short', 'HEAD');
  if (branch) {
    const remote = git(repo, 'rev-parse', '--verify', '--quiet', `refs/remotes/origin/${branch}`);
    row.remote = !remote ? 'no-tracking-ref' : remote === head ? 'pushed' : 'different';
    const matches = prs?.filter(pr => (pr.headRefName ?? pr.headRef) === branch);
    row.pr = matches?.map(pr => `#${pr.number}/${pr.state ?? pr.status}`).join(',') || undefined;
    if (matches?.some(pr => /^(open|draft)$/i.test(pr.state ?? pr.status))) row.hold ??= 'open-pr';
  } else row.remote = 'detached';
  if (wip) row.hold ??= 'wip';
  else if (scratch) row.hold ??= 'scratch';
  if (row.merged !== 'YES') row.hold ??= 'review-history';
  try { row.size = sizeOf(dir); } catch { row.hold ??= 'unreadable'; }
}

function audit({ values, positionals }) {
  if (values.help) return console.log(usage);
  if (positionals.length > 1 || values.base === '') throw new Error(usage);
  const repo = realpathSync(positionals[0] ?? '.');
  const rows = inventory(repo);
  const candidates = values.base ? [values.base] : ['origin/HEAD', 'origin/main', 'origin/master'];
  let sha;
  const base = candidates.find(ref => {
    sha = git(repo, 'rev-parse', '--verify', '--quiet', '--end-of-options', `${ref}^{commit}`);
    return sha !== null;
  });
  if (!base) throw new Error('No local base ref found; pass -b <ref>.');
  let prs;
  if (values.pr) {
    const args = ['pr', 'list', '--state', 'all', '--limit', '1000', '--json'];
    prs = json(repo, 'origin', ...args, 'number,status,headRef') ?? json(repo, 'gh', ...args, 'number,state,headRefName');
    if (!Array.isArray(prs)) { prs = null; console.error('warn: PR state unavailable'); }
  }
  console.log(`# local base: ${base} ${sha}; active/pinned sessions require separate verification`);
  console.log('TYPE\tBYTES\tAGE\tMERGED\tDIRTY\tREMOTE\tPR\tSESSION\tBUCKET\tWORKTREE\tMOUNT');
  for (const row of rows) inspect(repo, row, sha, prs);
  rows.sort((a, b) => (b.size ?? -1) - (a.size ?? -1));
  for (const r of rows) {
    const cells = [r.kind, r.size, r.age, r.merged, r.dirty, r.remote, r.pr, r.session,
      r.hold ? `hold-${r.hold}` : 'verify-session', r.dir, r.name];
    console.log(cells.map(value => String(value ?? '?').replace(/[\t\r\n]/g, c => JSON.stringify(c).slice(1, -1))).join('\t'));
  }
}

try {
  audit(parseArgs({ allowPositionals: true, options: {
    base: { type: 'string', short: 'b' }, pr: { type: 'boolean' }, help: { type: 'boolean', short: 'h' },
  } }));
} catch (error) {
  console.error(error.message);
  process.exitCode = error.code?.startsWith('ERR_PARSE_ARGS') ? 2 : 1;
}
