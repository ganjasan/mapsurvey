# Proposal

## Why

Self-hosters are pointed at the README Docker install, but that page never says what machine the Compose stack needs. A search of `master`, every remote branch, git history, the help FAQ, and `docs/OVERVIEW.md` found install steps and no published VPS requirements.

## What Changes

- `README.md`: add a short "Minimum VPS requirements" section next to the Docker production install, covering CPU, RAM, disk, and required software, and link it from that install block.
- `docs/OVERVIEW.md`: point the existing Docker quick start at the README section.
- Help FAQ (English and German): mention the README requirements next to the existing installation-steps sentence.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `project-governance-docs`: README and the functional overview document the self-host VPS minimums.
- `help-site`: the self-host FAQ answer points at those README requirements.

## Impact

- Docs only: `README.md`, `docs/OVERVIEW.md`, `help/src/content/docs/faq.md`, `help/src/content/docs/de/faq.md`.
- No application code, migrations, or deploy config.
