#!/usr/bin/env node
import { cp, mkdir, rename, stat } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const source = path.join(here, 'skill', 'diagram-draw');
const dshHome = process.env.DSH_HOME || path.join(os.homedir(), '.dsh');
const skillsRoot = path.join(dshHome, 'skills');
const target = path.join(skillsRoot, 'diagram-draw');

try {
  await stat(path.join(source, 'SKILL.md'));
} catch {
  console.error(`diagram-draw source not found: ${source}`);
  process.exit(1);
}

await mkdir(skillsRoot, { recursive: true });
try {
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\..+$/, '');
  await rename(target, `${target}.backup-${stamp}`);
  console.log(`existing skill moved to ${target}.backup-${stamp}`);
} catch {
  // No existing skill.
}
await cp(source, target, { recursive: true, force: true });
console.log(`installed diagram-draw -> ${target}`);
console.log('Now install the dsh-diagram-studio bundle, then refresh DSH.');
