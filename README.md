# Agents Orchestrator

An open-source toolkit for a solo developer to run a review, test a change, or coordinate a feature through Codex. The planned installation pins shared workflows as a Git submodule and keeps project overrides local by default.

**Milestone 2** includes a read-only configuration validator. Initialization, native file generation and agent execution are still planned.

## Develop locally

From the repository root, use Python 3.11 or newer. Install the dependency in a virtual environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python tests/check_schemas.py -v
PYTHONPATH=src python -m unittest discover -s tests -v
```

CI runs the same tests on Python 3.11, 3.13 and 3.14 for pull requests targeting `dev` or `main` and pushes to either branch. Run the tests locally before opening a pull request.

## Validate a consumer

From a consumer with this toolkit revision pinned at `.orchestrator/`, use Python 3.11+ in a virtual environment with `jsonschema>=4.18,<5` installed. A4 will automate setup. The required `.orchestrator-local/config.toml` can contain just `schema_version = 1`. Keep this directory ignored.

```sh
python .orchestrator/scripts/validate.py
python .orchestrator/scripts/validate.py --verbose
python .orchestrator/scripts/validate.py --json
```

To try validation from a toolkit checkout after the development setup, use a temporary project.

```sh
sample=$(mktemp -d)
cp -R examples/v1/minimal "$sample/.orchestrator-local"
python scripts/validate.py --project "$sample" --verbose
```

The script uses the defaults and schemas from its own checkout. Validation runs offline and leaves the files unchanged. See [output and exit codes](docs/configuration.md#validation-command).

## Planned workflow

1. Explicitly request a specialist or the full workflow. Ordinary sessions stay unchanged.
2. One agent edits at a time. Other agents can inspect the same revision in parallel.
3. Combine selected feature commits on a temporary ai-dev branch and test them together.
4. Present individual or combined pull requests targeting dev. The developer alone approves and merges.

## Project guide

- [Architecture](docs/architecture.md) covers the installation contract and permission boundaries.
- [Configuration v1](docs/configuration.md) defines the resolver inputs and validation examples.
- [Decisions](docs/decisions.md) records tradeoffs and unresolved experiments.
- [Roadmap](docs/roadmap.md) defines milestone demos.
- [Backlog](docs/backlog.md) tracks individual tasks and evidence.
- [Contributing](CONTRIBUTING.md) explains branch, review and release conventions.
- [Development instructions](AGENTS.md) explain how to contribute.

Released under the [MIT License](LICENSE).
