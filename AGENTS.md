# Working on Agents Orchestrator

This repository builds the toolkit. Do not activate orchestration automatically or depend on a working installation to develop the first stable version.

- Read README.md and docs/backlog.md. Use the current task's acceptance criteria. Keep runtime-specific code separate from project configuration.
- Make routine implementation choices independently. Ask before changing architecture, product behavior or significant tradeoffs. Continue unaffected work.
- Use one writer. Only the coordinator may delegate when explicitly requested. Preserve user edits and unrelated Codex settings.
- Start a codex/* branch from current dev. Scope each PR to one independently reviewable task targeting dev. Follow CONTRIBUTING.md. Never update dev, staging or main. Use disposable repositories for tests and no live credentials.
- Keep generated consumer files, private overrides and credentials out of commits.
- Run the README tests and git diff --check. Report skipped checks. Update the backlog with evidence and record significant decisions in docs/decisions.md.
