# Diagram Studio

**Spec-driven diagram review, deterministic doctor, and natural-language repair for DSH + `diagram-draw`.**

[![npm](https://img.shields.io/npm/v/dsh-diagram-studio)](https://www.npmjs.com/package/dsh-diagram-studio)
[![CI](https://github.com/chillydusk/dsh-diagram-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/chillydusk/dsh-diagram-studio/actions/workflows/ci.yml)

Diagram Studio is a DeepSeek Harness (DSH) plugin that turns diagram correction into a reviewable loop:

```text
spec → blueprint → SVG/PNG/HTML → doctor → repair plan → atomic patch → re-render
```

It never calls an image-generation API. `blueprint.json` remains the only source; the Host runs local `diagram-draw` scripts.

![Diagram Studio](docs/cover.png)

## Features

- Two-column top deck: prompt on the left, current diagram/delete/refresh/reference on the right; collapses to one column in narrow panels
- Text-to-diagram prompt: describe the diagram in one line; a new conversation is created and opened, the agent chooses the type, writes `blueprint.json`, and renders it
- PNG preview with a full-screen lightbox and download
- Toolbar delete action with a confirmation dialog; removes the whole `diagrams/<slug>` directory
- Click a block to select it; click a node/edge in the list to jump
- Node labels, positions, shapes, font sizes
- Edge arrows, solid/dashed style, edge names
- Canvas ratio, auto/grid layout, columns, rows, gaps, margins, font/line widths, style profile
- Spec card (`blueprint.spec`) for required nodes, edges, groups, and constraints
- Deterministic doctor: missing nodes/edges, broken endpoints, duplicate edges, orphan nodes, group references, node limits, missing labels, out-of-bounds, overlap, estimated crossings
- Natural-language repair: the agent writes `repair-plan.json`; select operations and apply atomically
- Reference image drop: saves into `diagrams/ref-*` and triggers observation → blueprint → render
- Undo history, rendered changelog, light/dark theme tokens

## Install

1. Install the skill:

```powershell
node install-skill.mjs
```

or:

```powershell
.\install-skill.ps1
```

This copies `skill/diagram-draw` to `~/.dsh/skills/diagram-draw`.

2. Install the latest `dsh-diagram-studio-*.tgz` from GitHub Releases as a local bundle (or install this directory). The npm package name is `dsh-diagram-studio`; make sure npm `latest` is the current release and avoid the old `1.0.0`, which has a mismatched Client module id.
3. Disable/enable the `diagram-studio` row and refresh DSH.

Open **Diagram Studio** from the left sidebar or the right-side **Diagram Studio** guide tab.

## Requirements

- DSH `>=0.2.2-rc.1 <0.3.0` with Client plugin support
- Node.js 20+
- Python 3.10+
- Pillow
- A CJK font (Microsoft YaHei, Noto Sans SC, etc.)
- Edge/Chrome for PNG export; SVG/HTML work without it

## Develop

```powershell
npm test
npm run check
npm pack --dry-run
python -m unittest discover -s skill/diagram-draw/tests
```

## Release

Push a `v*` tag to create a GitHub Release with the packed tarball. The **Publish npm** workflow publishes it when the repository has an `NPM_TOKEN` secret with publish access and 2FA bypass.

## Architecture

```text
client.js  → sidebar/main UI, preview, specs, doctor, repair plan
index.js   → same-origin Host API, local process bridge, reference/repair prompts
skill/     → diagram-draw renderer, patches, doctor, layout/routing
```

## Limits

- Block diagrams have full node/edge editing; timing/circuit diagrams are preview-only in 1.x.
- The doctor is deterministic and cannot infer a missing business concept unless it is in the spec.
- Natural-language repair needs an active agent session.
- Reference replication needs a model with image input.

## Security

Diagram rendering is local; no image API or external renderer. Repair requests and reference images are sent to the active DSH model through session prompts. The Host only touches `<workspace>/diagrams/<slug>/`, rejects path traversal, limits reference uploads, and applies patches only after a successful temporary render.

## License

MIT. See [LICENSE](LICENSE).

[中文 README](README.md)
