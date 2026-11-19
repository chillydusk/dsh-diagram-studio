# Contributing

Thanks for helping improve Diagram Studio.

## Setup

```powershell
git clone https://github.com/chillydusk/dsh-diagram-studio.git
cd dsh-diagram-studio
node install-skill.mjs
npm test
```

Python tests need Python 3.10+ and Pillow:

```powershell
python -m pip install Pillow
python -m unittest discover -s skill/diagram-draw/tests
```

## Checks before a PR

```powershell
npm test
npm run check
npm pack --dry-run
python -m unittest discover -s skill/diagram-draw/tests
```

- Keep `blueprint.json` as the only diagram source; do not hand-edit generated SVG/PNG/HTML.
- Render changes must stay deterministic.
- Add or update a test when changing `doctor.py`, `patch.py`, layout, or routing.
- Keep UI strings localized in `client.js` ZH/EN and plugin metadata in `locale/*.json`.
- Use only DSH theme tokens for plugin UI colors.

## Commit style

Use a short imperative subject, for example:

```text
fix: keep reference.png out of preview selection
docs: add plugin detail preview
```

## Release

Maintainers bump `package.json`, update `CHANGELOG.md`, run the checks, then push a `v*` tag. The release workflow attaches the packed npm tarball to the GitHub Release.
