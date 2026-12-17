# Agents Orchestrator

An open-source toolkit for a solo developer to run a review, test a change, or coordinate a feature through Codex. The planned installation pins shared workflows as a Git submodule and keeps project overrides local by default.

**Milestone 1** establishes the Python package, contributor instructions, design records and test workflow. The installer, agents and GitHub automation are still planned.

## Develop locally

From the repository root, use Python 3.11 or newer. The current checks use only the standard library.

```sh
python3 -m venv .venv
source .venv/bin/activate
PYTHONPATH=src python -m unittest discover -s tests -v
```

CI runs the same tests on Python 3.11, 3.13 and 3.14 for pull requests targeting `dev` or `main` and pushes to either branch. Run the tests locally before opening a pull request.

## Planned workflow

1. Explicitly request a specialist or the full workflow. Ordinary sessions stay unchanged.
2. One agent edits at a time. Other agents can inspect the same revision in parallel.
3. Combine selected feature commits on a temporary ai-dev branch and test them together.
4. Present individual or combined pull requests targeting dev. The developer alone approves and merges.

## Project guide

- [Architecture](docs/architecture.md) covers the installation contract and permission boundaries.
- [Configuration v1](docs/configuration.md) defines the planned resolver inputs and validation examples.
- [Decisions](docs/decisions.md) records tradeoffs and unresolved experiments.
- [Roadmap](docs/roadmap.md) defines milestone demos.
- [Backlog](docs/backlog.md) tracks individual tasks and evidence.
- [Contributing](CONTRIBUTING.md) explains branch, review and release conventions.
- [Development instructions](AGENTS.md) explain how to contribute.

Released under the [MIT License](LICENSE).
