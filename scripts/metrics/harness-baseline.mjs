#!/usr/bin/env node
// harness-baseline.mjs — measure what the Claude Code harness costs before the
// first user token of a session. Run it after any harness change to see whether
// the change actually moved the number, rather than assuming it did.
//
//   node scripts/metrics/harness-baseline.mjs --repo=DIR --transcript-key=KEY [<session id>] [--json]
//
// Without a session id it reads the newest session of the project. --repo is the project's
// directory; --transcript-key names its folder under ~/.claude/projects and is derived once, by
// `plasma metrics` (plasma/cli.py transcript_key). Both are required: this script no longer
// guesses them from where it lives.
//
// It counts three things:
//   1. Session-start attachments (hook stdout, the skill and agent listings, MCP
//      instructions) read from the session transcript.
//   2. The always-on instruction chain: the CLAUDE.md, CLAUDE.local.md and
//      .claude/CLAUDE.md of the repo and of every directory above it (with none of
//      them anywhere there, every AGENTS.md instead), user CLAUDE.md, every
//      .claude/rules file with no `paths:` frontmatter, and the files an `@path`
//      line of any of these names outside a fenced block, one level deep. Rules WITH `paths:`
//      are path-gated and cost nothing at startup, so they are reported separately.
//   3. The auto-memory index, which loads every session.

import { readFileSync, readdirSync, existsSync, statSync, realpathSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { homedir } from 'node:os';

const args = process.argv.slice(2);
const flag = (name) => (args.find((a) => a.startsWith(`--${name}=`)) ?? '').slice(name.length + 3);
const asJson = args.includes('--json');
const wantedId = args.find((a) => !a.startsWith('--'));
for (const name of ['repo', 'transcript-key']) {
  if (!flag(name)) {
    console.error(`FAIL: --${name}=... is required`);
    process.exit(1);
  }
}
const REPO = resolve(flag('repo'));
const SESSIONS = join(homedir(), '.claude', 'projects', flag('transcript-key'));
const MEMORY = join(SESSIONS, 'memory', 'MEMORY.md');

const size = (p) => (existsSync(p) ? statSync(p).size : 0);

function newestSession() {
  if (!existsSync(SESSIONS)) return null;
  const files = readdirSync(SESSIONS)
    .filter((f) => f.endsWith('.jsonl'))
    .map((f) => ({ f, m: statSync(join(SESSIONS, f)).mtimeMs }))
    .sort((a, b) => b.m - a.m);
  return files.length ? join(SESSIONS, files[0].f) : null;
}

// Session-start attachments: the listings, MCP instructions, and SessionStart
// hook stdout. Each type is counted once, at its first appearance, because these
// are emitted before the model can act on anything you typed. Per-turn hooks
// (UserPromptSubmit) are excluded; they recur and are not part of the baseline.
const STARTUP_TYPES = new Set([
  'skill_listing',
  'agent_listing_delta',
  'deferred_tools_delta',
  'mcp_instructions_delta',
]);

function readAttachments(file) {
  const out = {};
  const seen = new Set();
  for (const line of readFileSync(file, 'utf8').split('\n')) {
    if (!line.trim()) continue;
    let d;
    try { d = JSON.parse(line); } catch { continue; }
    const a = d.attachment;
    if (!a) continue;
    const isStartupHook =
      a.type === 'hook_success' && String(a.hookEvent || a.hookName || '').startsWith('SessionStart');
    if (!isStartupHook && !STARTUP_TYPES.has(a.type)) continue;
    const key = isStartupHook ? 'SessionStart hook stdout' : a.type;
    if (seen.has(key) && !isStartupHook) continue;
    seen.add(key);
    out[key] = (out[key] || 0) + JSON.stringify(a).length;
  }
  return out;
}

// A rule file without `paths:` frontmatter loads unconditionally.
function walkRules(dir, always, gated) {
  if (!existsSync(dir)) return;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) { walkRules(p, always, gated); continue; }
    if (!e.name.endsWith('.md')) continue;
    const head = readFileSync(p, 'utf8').slice(0, 600);
    const fm = head.startsWith('---') ? head.slice(3, head.indexOf('---', 3)) : '';
    (/^\s*paths:/m.test(fm) ? gated : always).push([p, size(p)]);
  }
}

const file = wantedId
  ? join(SESSIONS, `${wantedId}.jsonl`)
  : newestSession();

if (!file || !existsSync(file)) {
  console.error(`No session transcript found under ${SESSIONS}`);
  process.exit(1);
}

const attachments = readAttachments(file);
const always = [];
const gated = [];
walkRules(join(REPO, '.claude', 'rules'), always, gated);

// Claude Code also loads the instructions of every directory above the working directory.
const chain = [REPO];
while (dirname(chain.at(-1)) !== chain.at(-1)) chain.push(dirname(chain.at(-1)));

const isFile = (p) => existsSync(p) && statSync(p).isFile();
const USER_MD = join(homedir(), '.claude', 'CLAUDE.md');
// A directory above the repo may be the home folder, whose .claude/CLAUDE.md is the user's file: it is
// counted as `CLAUDE.md (user)` already and stays out of the project's chain.
const isHome = (d) => realpathSync.native(d) === realpathSync.native(homedir());
const found = (names) => chain.flatMap((d) => names
  .map((name) => ({ d, name, p: join(d, name) }))
  .filter((f) => isFile(f.p) && !(f.name === '.claude/CLAUDE.md' && isHome(f.d))));
// One Claude file anywhere on the chain and no AGENTS.md is read (docs/harness-facts.md).
const claude = found(['CLAUDE.md', 'CLAUDE.local.md', '.claude/CLAUDE.md']);
const read = claude.length ? claude : found(['AGENTS.md']);
if (!read.length) console.error(`warning: no CLAUDE.md or AGENTS.md in ${REPO} or above it, so the project chain reads 0 B`);

const agentsLabel = claude.length ? 'AGENTS.md (imported by CLAUDE.md)' : 'AGENTS.md (project)';
const instructions = {
  'CLAUDE.md (project)': size(join(REPO, 'CLAUDE.md')),
  'CLAUDE.local.md (project)': size(join(REPO, 'CLAUDE.local.md')),
  [agentsLabel]: 0,
  'CLAUDE.md (user)': size(USER_MD),
  'MEMORY.md (auto-memory index)': size(MEMORY),
  'rules with no paths: (always on)': always.reduce((n, [, b]) => n + b, 0),
};
for (const f of read) instructions[f.d === REPO ? `${f.name} (project)` : `${f.p} (ancestor)`] = size(f.p);

// As _unfenced in plasma/cli.py: an `@` line in a fenced example is not a directive.
function unfenced(text) {
  let fence = '';
  return text.split('\n').filter((line) => {
    const [all, mark] = line.match(/^\s*(`{3,}|~{3,})/) ?? [];
    if (!fence) { fence = mark ?? ''; return !mark; }
    if (mark?.startsWith(fence) && !line.slice(all.length).trim()) fence = '';
    return false;
  }).join('\n');
}

// An `@path` line loads that file as well; a file counted once, by its real path, is not counted again.
const documents = [...read.map((f) => f.p), USER_MD, ...always.map(([p]) => p)].filter(isFile);
const counted = new Set(documents.map((p) => realpathSync.native(p)));
for (const doc of documents) {
  for (const [, at] of unfenced(readFileSync(doc, 'utf8')).matchAll(/^[ \t]*@([^\s[\]()]+)[ \t\r]*$/gm)) {
    const p = resolve(dirname(doc), at.replace(/^~(?=[\\/])/, () => homedir()));
    if (!isFile(p) || counted.has(realpathSync.native(p))) continue;
    counted.add(realpathSync.native(p));
    const agents = p === join(REPO, 'AGENTS.md') && doc === join(REPO, 'CLAUDE.md');
    instructions[agents ? agentsLabel : `${p} (@ import)`] = size(p);
  }
}

const sum = (o) => Object.values(o).reduce((a, b) => a + b, 0);
const total = sum(attachments) + sum(instructions);

if (asJson) {
  console.log(JSON.stringify({ session: file, attachments, instructions, total }, null, 2));
} else {
  const row = ([k, v]) => `  ${k.padEnd(44)}${String(v).padStart(8)} B  ${((v / total) * 100).toFixed(1).padStart(5)}%`;
  console.log(`session: ${file}`);
  console.log('note: attachment sizes are historical (what that session loaded);');
  console.log('      file sizes are read live. For a clean before/after, compare');
  console.log('      two sessions, not one session against the current disk.\n');
  console.log('Session-start attachments');
  Object.entries(attachments).sort((a, b) => b[1] - a[1]).forEach((e) => console.log(row(e)));
  console.log('\nAlways-on instructions');
  Object.entries(instructions).sort((a, b) => b[1] - a[1]).forEach((e) => console.log(row(e)));
  console.log(`\n  ${'TOTAL before the first user token'.padEnd(44)}${String(total).padStart(8)} B  ~${Math.round(total / 4)} tokens`);
  if (gated.length) {
    const g = gated.reduce((n, [, b]) => n + b, 0);
    console.log(`\n  ${gated.length} path-gated rule files (${g} B) cost nothing at startup.`);
  }
}
