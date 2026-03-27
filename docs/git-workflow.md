# Git Workflow

Branching model:

- Default model: `trunk-based`
- Long-running work uses short-lived feature branches from `main`

Branch naming:

- `feature/<scope>-<short-name>`
- `fix/<scope>-<short-name>`
- `chore/<scope>-<short-name>`
- `release/<version>`

Commit convention:

- Conventional Commits
- Examples: `feat: add embedded query index`, `test: extend resolved metric coverage`

Release policy:

- SemVer
- Update `CHANGELOG.md` before tagging a release

PR checklist:

- Summary of changes
- Validation/testing notes
- Risk assessment
- Follow-up items if scope is partial
