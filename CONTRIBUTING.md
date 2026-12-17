# Contributing to Agents Orchestrator

Start from the latest `dev` and open one pull request per independently reviewable task. A task should have a clear outcome that can be tested and reviewed on its own. Check the [backlog](docs/backlog.md) for acceptance criteria.

## Prepare a change

1. Create a short-lived branch. For example, run `git fetch origin` and then `git switch --no-track -c codex/config-resolver origin/dev`. In a fork, use the remote for the upstream repository as the starting point.
2. Keep the change focused. Include relevant tests and documentation. Use disposable repositories and test data. Keep credentials, private overrides and generated consumer files out of Git.
3. Run the [README checks](README.md#develop-locally) and `git diff --check`. Record evidence in the backlog and significant decisions in the [decision log](docs/decisions.md).
4. Open a draft PR targeting `dev`. Describe how to verify the change, including any skipped checks. Mark it ready when the scope and evidence are complete.

## Review and release

The maintainer reviews the final diff and merges manually. While this is a solo project, no separate GitHub approval is required. Resolve review conversations and ensure the branch is current with its target. All three CI jobs (Python 3.11, 3.13 and 3.14) must pass on the current revision. Refresh checks if the inputs change.

Squash task PRs into `dev`. Keep the source branch until the PR is merged or closed. For releases, open a PR from `dev` into `main` and use a merge commit. Defer a separate `staging` branch until a release needs it.
