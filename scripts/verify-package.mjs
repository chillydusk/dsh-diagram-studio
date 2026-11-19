#!/usr/bin/env node
import assert from 'node:assert/strict';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const pkg = JSON.parse(await readFile(path.join(root, 'package.json'), 'utf8'));

assert.equal(pkg.name, 'dsh-diagram-studio');
assert.equal(pkg.private, false);
assert.ok(pkg.version && /^\d+\.\d+\.\d+/.test(pkg.version), 'semver version');
assert.equal(pkg.license, 'MIT');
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

const skill = await readFile(path.join(root, 'skill', 'diagram-draw', 'SKILL.md'), 'utf8');
assert.match(skill, /blueprint\.json/, 'skill references blueprint');
for (const script of ['render.py', 'patch.py', 'doctor.py']) {
  await stat(path.join(root, 'skill', 'diagram-draw', 'scripts', script));
}

console.log(`verified ${pkg.name}@${pkg.version}: ${files.length} required files, 2 locales, detail preview, skill`);
