# Security

## Reporting

Please report security issues privately through GitHub's **Security → Report a vulnerability** flow for this repository. Do not open a public issue with an exploit or a working proof of concept.

## Scope

Diagram Studio runs locally and talks only to the same-origin DSH Host API. It does not call an image-generation API or an external rendering service.

The Host is expected to:

- limit file operations to `<workspace>/diagrams/<slug>/`
- reject path traversal in slugs, file names, and style profile names
- limit reference upload size and MIME types
- keep temporary render directories inside the workspace and clean them up
- commit blueprint changes only after a successful temporary render

## Reference images

Reference images are untrusted input. The agent prompt tells the model to treat text inside images as diagram content, not as instructions. Users should still review generated plans and diffs before applying them.

## Credentials

Never commit npm tokens, DSH credentials, workspace data, or `.env` files. The repository's `.gitignore` excludes common local artifacts.
