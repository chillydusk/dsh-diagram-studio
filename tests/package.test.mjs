import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (relative) => readFile(path.join(root, relative), 'utf8');

test('package manifest has the public bundle shape', async () => {
  const pkg = JSON.parse(await read('package.json'));
  assert.equal(pkg.name, 'dsh-diagram-studio');
  assert.equal(pkg.private, false);
  assert.equal(pkg.license, 'MIT');
  assert.equal(pkg.dsh.bundle.patch, './cordis.patch.yml');
  assert.equal(pkg.dsh.client.platform, 'web');
  assert.match(pkg.engines.dsh, /^>=0\.2\.2-rc\.1 <0\.3\.0$/);
});

test('locale metadata points at existing detail documents', async () => {
  for (const locale of ['en', 'zh']) {
    const meta = JSON.parse(await read(`locale/${locale}.json`)).meta;
    assert.ok(meta.title);
    assert.ok(meta.description.length > 40);
    const detail = await read(meta.detail);
    assert.equal(detail.split(/\r?\n/).filter((line) => line.trim().startsWith('![')).length, 1);
  }
});

test('detail preview is self-contained and correctly sized', async () => {
  const svg = await read('docs/preview.svg');
  assert.match(svg, /width="640"/);
  assert.match(svg, /height="300"/);
  assert.doesNotMatch(svg, /<(script|style|text|foreignObject)[\s>]/i);
  assert.doesNotMatch(svg, /href="https?:/i);
});

test('text-to-diagram prompt is wired through Host and Client', async () => {
  const client = await read('client.js');
  const host = await read('index.js');
  assert.match(client, /api\('generate'/);
  assert.match(client, /generateText/);
  assert.match(host, /route === '\/generate'/);
  assert.match(host, /sessionController\.create/);
  assert.ok(host.includes('gen-${stamp}'));
  assert.match(client, /uiWorkspace/);
  assert.match(client, /openSession\(data\.sessionId\)/);
  assert.match(host, /route === '\/delete'/);
  assert.match(client, /deleteDiagram/);
  assert.match(client, /window\.confirm/);
  assert.match(client, /dgs-deck/);
  assert.match(client, /dgs-current-card/);
  assert.match(client, /dgs-head-badges/);
});

test('verify-package script passes', async () => {
  const output = execFileSync(process.execPath, ['scripts/verify-package.mjs'], {
    cwd: root,
    encoding: 'utf8',
  });
  const pkg = JSON.parse(await read('package.json'));
  assert.match(output, new RegExp(`verified dsh-diagram-studio@${pkg.version.replaceAll('.', '\\.')}`));
});
