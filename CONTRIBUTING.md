# Contributing to Mouse Avg Reward

Contributions are welcome — bug reports, fixes, tests, and documentation improvements.

## Ways to contribute

- **Bug reports** — open a GitHub issue with a minimal reproduction and the full error traceback.
- **Feature requests** — open an issue describing the use case before writing code.
- **Pull requests** — see the workflow below.
- **Documentation** — edits to the README or docstrings are welcome.

## Development setup

```bash
git clone https://github.com/micahr234/mouse-avg-reward.git
cd mouse-avg-reward
source install.sh
```

This installs the package in editable mode with dev dependencies.

## Pull request workflow

1. Fork the repository and create a branch from `main`.
2. Make your changes. Keep commits focused — one logical change per commit.
3. Run tests (`.venv/bin/pytest`) and check for type errors (`.venv/bin/pyright src/ tests/`) before opening a PR.
4. Open a pull request against `main` with a clear description of what changed and why.

Tests live under [`tests/`](tests/). If you add a feature, add or extend a test there.

## Code style

- Python 3.13+, type-annotated throughout.
- Public API in `__init__.py`; implementation in `wrapper.py`.
- Avoid silent fallbacks — if a precondition isn't met, raise a clear error.
- Comments should explain *why*, not *what*.

## Questions

Open a GitHub Discussion or issue.

## GitHub releases

Releases are identified by annotated GitHub tags. This repository does not
publish packages to PyPI.

1. Update `version` in `pyproject.toml` and the release notes in `CHANGELOG.md`.
2. Run the project checks, build the distributions, and validate their metadata.
3. Commit and push the reviewed changes to `main`.
4. Create and push an annotated tag matching the package version (`vX.Y.Z`).

Install a release from its GitHub tag, or clone the repository and use its
installation script for development.
