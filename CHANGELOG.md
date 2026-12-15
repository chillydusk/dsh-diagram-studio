# Changelog

## 1.5.0

- Rebuilt the top of the workbench as the selected A layout: a two-column deck with the text-to-diagram prompt beside the current-diagram card.
- Merged the current-diagram selector, delete/refresh actions, and reference-image upload into one card; removed the separate toolbar and full-width dropzone.
- Added local-rendering and new-chat status badges, colored card accents, and stronger blue/green/amber/violet cues while still deriving from DSH theme tokens.
- Narrow layouts now collapse the deck to one column and keep the reference upload close to the current diagram.

## 1.4.0

- Added a quick Delete action next to the diagram selector, with a confirmation dialog that names the exact directory to remove.
- Added guarded `POST /diagram-studio/api/delete` support; it requires explicit confirmation and resolves the target inside `<workspace>/diagrams/`.
- Emptying the list now clears the stale blueprint/preview state and shows the empty state again.

## 1.3.0

- Text-to-diagram generation now creates a fresh conversation in the current workspace instead of appending to the open chat.
- The new conversation is titled `画图：<request>` and opens automatically after the prompt is accepted.
- The generation prompt is queued in that conversation; the current conversation is left untouched.
- Reference-image replication still uses the current conversation.

## 1.2.1

- Refined the visual system: softer layered surfaces, clearer header hierarchy, tighter typography, focus rings, hover states, and a subtler preview canvas.
- Turned the reference-image dropzone into a compact secondary row so the text-to-diagram prompt stays the primary action.
- Added responsive spacing for narrow sidebars, a Chinese studio title, and reduced-motion handling.

## 1.2.0

- Added a text-to-diagram prompt: describe the target in one line, press Generate (or Ctrl+Enter), and the active agent writes a new `diagrams/gen-*` blueprint and renders it.
- The new prompt is visible above the reference-image dropzone, so a reference image is no longer required to start.
- Added a visible generation progress row and a dedicated locale set for the new flow.
- Updated plugin metadata, README, and detail copy to describe the lower-barrier start path.

## 1.1.2

- Declared host compatibility with `engines.dsh: >=0.2.2-rc.1 <0.3.0`, verified against DSH `0.2.2-rc.5`.
- Plugin-market metadata now exposes a concrete DSH range so discovery can show this release as compatible with the running 0.2.2 line.
- Added the host range to the English and Chinese README requirement sections.

## 1.1.1

- Fixed the Client module id to match the package name (`dsh-diagram-studio`), so installed bundles can resolve and update correctly.
- Added SVG/HTML fallback when Edge/Chrome is unavailable; PNG failure no longer aborts the whole render.
- Added macOS/Linux browser and font discovery, and `python3` fallback on non-Windows Hosts.
- Added CSP sandbox headers for served HTML/SVG, style-profile path validation, and a corrected reference session id.
- Added `DSH_HOME` support to both skill installers.
- Removed generated Python bytecode from the package and added a pack-time guard.
- Documented that repair requests and reference images reach the active model; rendering stays local.
- Localized remaining English UI operation strings and improved English metadata.
- Release workflow now runs tests, checks the tag/version pair, and fails on missing assets.

## 1.1.0

Marketplace-readiness release.

- Added a localized plugin detail page with a text-free 640×300 SVG preview.
- Added a self-contained `skill/diagram-draw` source tree and cross-platform installers.
- Added package metadata, repository links, README in Chinese and English, CONTRIBUTING, SECURITY, issue templates, and CI/release workflows.
- Added `npm run check` (manifest, locale, detail document, icon, file list, JS syntax) and `npm test`.
- Kept the 1.0.0 feature set: spec card, deterministic doctor, reviewable repair plans, reference drop, lightbox, undo, and overall layout controls.

## 1.0.0

First public release.

- Diagram Studio panel in the DSH Web UI, available from the left sidebar and the right sidebar guide tab.
- Preview rendered PNG and open a full-screen lightbox with download.
- Edit node labels, positions, shapes, and font sizes.
- Edit edge arrows, line style, labels, and direction names.
- Overall controls: canvas ratio, auto/grid layout, columns, rows, gaps, margins, font size, line width, edge width, and style profile.
- Spec card: `blueprint.spec` with intent, required nodes, required edges, groups, and constraints.
- Deterministic doctor with missing nodes/edges, broken endpoints, duplicate edges, orphan nodes, group references, node limits, missing labels, out-of-bounds, overlap, and estimated crossings.
- Natural-language repair requests: the agent writes a reviewable `repair-plan.json`; selected operations are applied atomically.
- Reference image drop: saves a new `diagrams/ref-*` folder and triggers an agent turn.
- Undo history; invalid patches never overwrite the blueprint.
- Rendered changelog; light/dark theme support.
