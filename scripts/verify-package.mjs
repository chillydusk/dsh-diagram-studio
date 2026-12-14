#!/usr/bin/env node
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readdir, readFile, rm, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const pkg = JSON.parse(await readFile(path.join(root, 'package.json'), 'utf8'));

assert.equal(pkg.name, 'dsh-diagram-studio');
assert.equal(pkg.private, false);
assert.ok(pkg.version && /^\d+\.\d+\.\d+/.test(pkg.version), 'semver version');
assert.equal(pkg.license, 'MIT');
assert.equal(typeof pkg.engines?.dsh, 'string', 'engines.dsh is required for market compatibility');
assert.ok(pkg.repository && pkg.repository.url, 'repository');
assert.ok(pkg.dsh && pkg.dsh.bundle && pkg.dsh.bundle.patch, 'dsh.bundle.patch');
assert.ok(pkg.files.includes('docs'), 'files includes docs');
assert.ok(pkg.files.includes('skill'), 'files includes skill');
assert.ok(pkg.files.includes('install-skill.mjs'), 'files includes installer');

const files = [
  'index.js', 'client.js', 'cordis.patch.yml', 'icon.svg',
  'README.md', 'README.en.md', 'LICENSE', 'CHANGELOG.md',
  'install-skill.mjs', 'install-skill.ps1',
  'docs/DETAIL.md', 'docs/DETAIL.zh.md', 'docs/preview.svg',
  'skill/diagram-draw/SKILL.md',
];
for (const file of files) {
  await stat(path.join(root, file)).catch(() => {
    throw new Error(`missing required file: ${file}`);
  });
}

const icon = await stat(path.join(root, 'icon.svg'));
assert.ok(icon.size > 0 && icon.size <= 256 * 1024, 'icon must be <= 256 KiB');
const iconText = await readFile(path.join(root, 'icon.svg'), 'utf8');
assert.match(iconText, /<svg[\s>]/, 'icon is SVG');
assert.doesNotMatch(iconText, /<script[\s>]/i, 'icon has no script');

for (const locale of ['en', 'zh']) {
  const meta = JSON.parse(await readFile(path.join(root, 'locale', `${locale}.json`), 'utf8')).meta;
  assert.ok(meta.title, `${locale} title`);
  assert.ok(meta.description && meta.description.length >= 40, `${locale} description`);
  assert.ok(meta.detail && /^docs\/.+\.md$/.test(meta.detail), `${locale} detail path`);
  const detailPath = path.join(root, meta.detail);
  const detail = await readFile(detailPath, 'utf8');
  const imageLines = detail.split(/\r?\n/).filter((line) => line.trim().startsWith('!['));
  assert.equal(imageLines.length, 1, `${locale} detail must contain exactly one image line`);
  const image = imageLines[0].match(/!\[[^\]]*\]\(([^)]+)\)/);
  assert.ok(image, `${locale} detail image syntax`);
  const previewPath = path.resolve(path.dirname(detailPath), image[1]);
  assert.ok(previewPath.startsWith(root + path.sep), `${locale} preview stays inside package`);
  const preview = await readFile(previewPath, 'utf8');
  assert.match(preview, /<svg[^>]*width="640"[^>]*height="300"/, 'preview is 640x300');
  assert.doesNotMatch(preview, /<(script|text|foreignObject|style)[\s>]/i, 'preview is text/script free');
  assert.doesNotMatch(preview, /href="https?:/i, 'preview has no remote href');
}

const patch = await readFile(path.join(root, 'cordis.patch.yml'), 'utf8');
assert.match(patch, /name:\s*'dsh-diagram-studio'/, 'patch package name');
const client = await readFile(path.join(root, 'client.js'), 'utf8');
assert.match(client, /id:\s*'dsh-diagram-studio'/, 'client module id must equal package name');
assert.doesNotMatch(client, /@local\/diagram-studio/, 'client module id must not use the local alias');

const skill = await readFile(path.join(root, 'skill', 'diagram-draw', 'SKILL.md'), 'utf8');
assert.match(skill, /blueprint\.json/, 'skill references blueprint');
for (const script of ['render.py', 'patch.py', 'doctor.py']) {
  await stat(path.join(root, 'skill', 'diagram-draw', 'scripts', script));
}

async function cleanBytecode(dir) {
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory() && entry.name === '__pycache__') {
      await rm(full, { recursive: true, force: true });
    } else if (entry.isDirectory()) {
      await cleanBytecode(full);
    }
  }
}
await cleanBytecode(path.join(root, 'skill'));

const npmCli = process.env.npm_execpath;
const npmCommand = npmCli ? process.execPath : (process.platform === 'win32' ? 'npm.cmd' : 'npm');
const npmArgs = npmCli
  ? [npmCli, 'pack', '--dry-run', '--ignore-scripts', '--json']
  : ['pack', '--dry-run', '--ignore-scripts', '--json'];
const packed = JSON.parse(execFileSync(npmCommand, npmArgs, {
  cwd: root,
  encoding: 'utf8',
  stdio: ['ignore', 'pipe', 'ignore'],
}))[0];
const packedPaths = packed.files.map((entry) => entry.path);
assert.ok(packedPaths.includes('docs/preview.svg'), 'detail preview is packed');
assert.ok(packedPaths.includes('skill/diagram-draw/SKILL.md'), 'skill is packed');
assert.equal(packedPaths.filter((name) => /(?:__pycache__|\.py[cod]$)/.test(name)).length, 0, 'packed tarball has no Python bytecode');

console.log(`verified ${pkg.name}@${pkg.version}: ${files.length} required files, ${packed.entryCount} packed files, 2 locales, detail preview, skill`);
