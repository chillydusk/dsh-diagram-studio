## What changed

<!-- One or two sentences. -->

## Verification

- [ ] `npm test`
- [ ] `npm run check`
- [ ] `python -m unittest discover -s skill/diagram-draw/tests`
- [ ] `npm pack --dry-run`
- [ ] Tested the installed plugin in DSH (describe if browser control was unavailable)

## Checklist

- [ ] `blueprint.json` remains the only diagram source.
- [ ] Rendering remains deterministic.
- [ ] Invalid patches cannot overwrite the blueprint.
- [ ] UI uses DSH theme tokens, not hard-coded page colors.
- [ ] Locale metadata updated if the plugin description or entry changed.
- [ ] No tokens, private paths, or workspace data included.
