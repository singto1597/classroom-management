#!/usr/bin/env node
/**
 * Validate the Agent Skills layout, manifest, archive, and symlink.
 *
 *   node scripts/check-agent-skills.mjs           # normal
 *   node scripts/check-agent-skills.mjs --strict  # also require tracked symlink mode 120000
 *
 * Node stdlib only — no `npm ci` needed in CI.
 */
import { existsSync, lstatSync, readFileSync, readdirSync, realpathSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execSync } from 'node:child_process';
import { dirname, join, relative, resolve } from 'node:path';

const ROOT = process.cwd();
const STRICT = process.argv.includes('--strict');
const errors = [];
const warnings = [];
const stats = { skills: 0, refs: 0, domains: 0, markers: 0, archive: 0 };

const fail = (msg) => errors.push(msg);
const warn = (msg) => warnings.push(msg);
const rel = (p) => relative(ROOT, p) || '.';
const linesOf = (text) => text.replace(/\n$/, '').split('\n');
const read = (p) => readFileSync(p, 'utf8');

function walk(dir, out = []) {
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) walk(p, out);
    else out.push(p);
  }
  return out;
}

function parseFrontmatter(text) {
  const lines = text.split(/\r?\n/);
  if (lines[0]?.trim() !== '---') return null;
  let end = -1;
  for (let i = 1; i < lines.length; i += 1) {
    if (lines[i].trim() === '---') { end = i; break; }
  }
  if (end < 0) return null;
  const meta = {};
  let key = null;
  for (const line of lines.slice(1, end)) {
    const m = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (m) {
      key = m[1];
      let value = m[2].trim();
      if (value === '>' || value === '|' || value === '>-' || value === '|-') value = '';
      meta[key] = value;
    } else if (key && /^\s+/.test(line)) {
      const value = line.trim();
      meta[key] = meta[key] ? `${meta[key]} ${value}` : value;
    }
  }
  return { meta, bodyStart: end + 1 };
}

function stripQuotes(value) {
  const v = (value || '').trim();
  if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
    return v.slice(1, -1);
  }
  return v;
}

// ---------- manifest ----------
const manifestPath = join(ROOT, 'docs/archive/skills-migration-manifest.json');
if (!existsSync(manifestPath)) fail('missing docs/archive/skills-migration-manifest.json');
let manifest = null;
if (existsSync(manifestPath)) {
  try {
    manifest = JSON.parse(read(manifestPath));
  } catch (err) {
    fail(`manifest is not valid JSON: ${err.message}`);
  }
}

if (manifest) {
  if (manifest.entries.length !== 305) fail(`manifest entries: ${manifest.entries.length}, expected 305`);
  const kinds = { skill: 0, domain: 0, archive: 0 };
  for (const e of manifest.entries) {
    if (!(e.kind in kinds)) fail(`manifest ${e.id}: invalid kind ${e.kind}`);
    else kinds[e.kind] += 1;
    if (!e.destination) fail(`manifest ${e.id}: missing destination`);
  }
  stats.archive = kinds.archive;
  if (kinds.skill !== manifest.totals.skill || kinds.domain !== manifest.totals.domain || kinds.archive !== manifest.totals.archive) {
    fail(`manifest totals mismatch: ${JSON.stringify(kinds)} vs ${JSON.stringify(manifest.totals)}`);
  }
  if (manifest.totals.headings !== 305 || manifest.totals.unmapped !== 0) {
    fail(`manifest totals not complete: ${JSON.stringify(manifest.totals)}`);
  }

  // archive hash and lines
  const archivePath = join(ROOT, 'docs/archive/legacy-skills.md');
  if (!existsSync(archivePath)) fail('missing docs/archive/legacy-skills.md');
  else {
    const buf = readFileSync(archivePath);
    const sha = createHash('sha256').update(buf).digest('hex');
    if (sha !== manifest.archive_sha256) fail(`archive sha256 ${sha} != manifest ${manifest.archive_sha256}`);
    const archiveLines = linesOf(buf.toString('utf8'));
    for (const e of manifest.entries.filter((x) => x.kind === 'archive')) {
      const line = archiveLines[e.original_line - 1];
      if (line !== e.original_heading) {
        fail(`archive ${e.id}: line ${e.original_line} is ${JSON.stringify(line)}, expected ${JSON.stringify(e.original_heading)}`);
      }
    }
  }
}

// ---------- skills ----------
const skillsDir = join(ROOT, '.agents/skills');
if (!existsSync(skillsDir)) fail('missing .agents/skills');
const skillDirs = existsSync(skillsDir)
  ? readdirSync(skillsDir).filter((n) => statSync(join(skillsDir, n)).isDirectory())
  : [];
for (const name of skillDirs) {
  stats.skills += 1;
  const dir = join(skillsDir, name);
  const skillPath = join(dir, 'SKILL.md');
  if (!existsSync(skillPath)) { fail(`${name}: missing SKILL.md`); continue; }
  const text = read(skillPath);
  const lines = linesOf(text);
  if (lines.length > 200) fail(`${name}/SKILL.md: ${lines.length} lines > 200`);
  if (/Date Added/i.test(text)) fail(`${name}/SKILL.md: contains Date Added`);

  const fm = parseFrontmatter(text);
  if (!fm) fail(`${name}/SKILL.md: missing/invalid YAML frontmatter`);
  else {
    const fmName = stripQuotes(fm.meta.name);
    const desc = stripQuotes(fm.meta.description);
    if (fmName !== name) fail(`${name}/SKILL.md: name ${JSON.stringify(fmName)} does not match folder`);
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(fmName)) fail(`${name}/SKILL.md: name must be lowercase alnum/hyphen`);
    if (fmName.length > 64) fail(`${name}/SKILL.md: name longer than 64 chars`);
    if (!desc) fail(`${name}/SKILL.md: missing description`);
    else if (desc.length > 1024) fail(`${name}/SKILL.md: description ${desc.length} chars > 1024`);
  }

  // links to references must exist
  const linkRe = /\]\((\.?\/?references\/[^)#\s]+)(?:#[^)]*)?\)/g;
  let m;
  while ((m = linkRe.exec(text)) !== null) {
    const target = resolve(dir, m[1]);
    if (!existsSync(target)) fail(`${name}/SKILL.md: broken reference link ${m[1]}`);
  }

  // reference line caps
  const refsDir = join(dir, 'references');
  if (!existsSync(refsDir)) { fail(`${name}: missing references/`); continue; }
  const refs = readdirSync(refsDir).filter((n) => n.endsWith('.md'));
  if (refs.length === 0) fail(`${name}: no references/*.md`);
  for (const r of refs) {
    stats.refs += 1;
    const p = join(refsDir, r);
    const t = read(p);
    const count = linesOf(t).length;
    if (count > 400) fail(`${name}/references/${r}: ${count} lines > 400`);
    if (/Date Added/i.test(t)) fail(`${name}/references/${r}: contains Date Added`);
  }
}

// ---------- domains ----------
const domainsDir = join(ROOT, 'docs/domains');
const domainFiles = existsSync(domainsDir) ? walk(domainsDir).filter((p) => p.endsWith('.md')) : [];
for (const p of domainFiles) {
  stats.domains += 1;
  const t = read(p);
  const count = linesOf(t).length;
  if (count > 400) fail(`${rel(p)}: ${count} lines > 400`);
  if (/Date Added/i.test(t)) fail(`${rel(p)}: contains Date Added`);
}

// ---------- origin markers ----------
const markerRe = /<!--\s*origin:\s*L(\d+)\s+sha:([0-9a-f]{12})\s*-->/g;
const found = new Map();
const markerFiles = [
  ...walk(skillsDir).filter((p) => p.includes('/references/') && p.endsWith('.md')),
  ...domainFiles,
];
for (const p of markerFiles) {
  const t = read(p);
  let m;
  while ((m = markerRe.exec(t)) !== null) {
    const key = `L${m[1]} ${m[2]}`;
    stats.markers += 1;
    found.set(key, (found.get(key) || 0) + 1);
  }
}
if (manifest) {
  const expected = new Set(manifest.entries.filter((e) => e.kind !== 'archive').map((e) => `${e.id} ${e.section_sha256.slice(0, 12)}`));
  const missing = [...expected].filter((k) => !found.has(k));
  const extra = [...found.keys()].filter((k) => !expected.has(k));
  const dups = [...found.entries()].filter(([, n]) => n > 1).map(([k, n]) => `${k} x${n}`);
  if (missing.length) fail(`missing origin markers (${missing.length}): ${missing.slice(0, 12).join(', ')}`);
  if (extra.length) fail(`unknown origin markers (${extra.length}): ${extra.slice(0, 12).join(', ')}`);
  if (dups.length) fail(`duplicate origin markers (${dups.length}): ${dups.slice(0, 12).join(', ')}`);

  const missingDest = [...new Set(manifest.entries.filter((e) => e.kind !== 'archive').map((e) => e.destination))]
    .filter((d) => !existsSync(join(ROOT, d)));
  if (missingDest.length) fail(`missing destination files (${missingDest.length}): ${missingDest.slice(0, 12).join(', ')}`);
}

// ---------- symlink ----------
const linkPath = join(ROOT, '.claude/skills');
if (!existsSync(linkPath)) fail('missing .claude/skills symlink');
else {
  const st = lstatSync(linkPath);
  if (!st.isSymbolicLink()) fail('.claude/skills is not a symlink');
  else {
    const a = realpathSync(linkPath);
    const b = realpathSync(join(ROOT, '.agents/skills'));
    if (a !== b) fail(`.claude/skills resolves to ${a}, expected ${b}`);
  }
  if (STRICT) {
    try {
      const out = execSync('git ls-files -s -- .claude/skills', { encoding: 'utf8' }).trim();
      if (!out) warn('.claude/skills is not tracked yet (expected after commit)');
      else {
        const mode = out.split(/\s+/)[0];
        if (mode !== '120000') fail(`.claude/skills git mode ${mode}, expected 120000`);
      }
    } catch {
      warn('could not run git ls-files for symlink mode');
    }
  }
}

// ---------- report ----------
console.log(`skills=${stats.skills} refs=${stats.refs} domains=${stats.domains} markers=${stats.markers} archive=${stats.archive}`);
for (const w of warnings) console.warn(`⚠️  ${w}`);
if (errors.length) {
  console.error(`\n❌ ${errors.length} error(s):`);
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}
console.log('✅ Agent Skills structure, manifest, archive, and symlink are valid.');
