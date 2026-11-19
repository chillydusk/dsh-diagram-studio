# Changelog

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
