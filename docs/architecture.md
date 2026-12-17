# Agents Orchestrator
Working design • 16 December 2026 • Design target • see [backlog](backlog.md) for implementation status

Install a versioned set of development workflows in a repository. A developer can ask Codex to review a diff, test a change, or take a scoped feature through a draft PR. Each repository owns its conventions. The developer controls release decisions.

## Confirmed scope • 16 December 2026

Build for one developer and one repository at a time. Publish generalized, open-source tooling with a documented portfolio demo. Start with Python scripts and local Codex. Keep Codex-specific output separate from reusable definitions. A packaged CLI, Claude Code, other runtimes, cloud execution, multiple writers, multi-repository coordination, a dashboard and a possible language change are deferred.

- Invoke orchestration explicitly. Ordinary Codex sessions stay unchanged. Only the coordinator delegates. Allow parallel reads and one writer across the checkout, including tests. Configure model and reasoning effort per role.
- Never commit generated output. Ignore .orchestrator-local/ by default. Allow explicit sharing of source configuration and overrides only. Keep run records private and credentials external. Ignore individual managed paths without hiding unrelated native files.
- Track this project manually in Markdown. Linear is an optional future integration for consumers.
- Local execution includes a proposed ChatGPT mobile Remote test against the always-on Mac. Confirm compatibility and explicit invocation on the actual host.

## Decisions carried forward

| Decision | Reason |
|---|---|
| Public agents-orchestrator repository pinned as .orchestrator/ | Projects can upgrade independently and reproduce a previous setup. |
| Project-owned .orchestrator-local/ overrides | Customizations survive upstream changes. Keep existing AGENTS.md and specs under project control. |
| Use native Codex roles and skills | A developer can invoke one specialist without running a pipeline or hosting a service. |
| Integrations are additive | A TOML section selects an integration. No parallel list of enable flags. GitHub first, Linear second. |
| Separate automation identity and external credentials | Distinguish bot changes from manual work. Keep secrets out of configuration, build output and run logs. |
| Feature branches and automated sandbox merges only | Only the developer promotes into dev, staging and production. |

## Proposed first experience

In a disposable repository with a small test suite, install the pinned submodule and run init, validate and build. Ask for a review of a deliberately broken change. The reviewer identifies the failing case with file and line evidence, leaves the diff untouched and offers a reproduction command. Repeat with a project-specific testing instruction and verify the reviewer follows it. This proves that customization reaches Codex.

## Installation contract

1. init discovers available integrations, offers missing sections and creates absent files. Repeating it preserves comments, existing values and unrelated files.
2. validate and build use one resolver. Load defaults, then project overrides. Use named replacements, additions and explicit role instruction appends per the [v1 contract](configuration.md). Defer other extension and removal semantics. Reject unknown keys and ambiguous names with a file and field location.
3. build previews changes, emits native role files under .codex/agents/ and skills under .agents/skills/, and references scripts in the submodule. Record generated paths and hashes. Halt on unmanaged collisions or manual edits. Rebuilding identical inputs should produce no diff.
4. update previews a pinned version change, validates compatibility, rebuilds and runs smoke tests. Restore the previous pin and rebuild on failure. Test rollback before publishing a release.

Example v1 project configuration

```toml
schema_version = 1

[github]
sandbox_prefix = "ai-dev/"
pr_base = "dev"
branch_prefix = "codex/"
draft = true

[linear]
team = "ENG"
```

Removing Linear leaves GitHub intact. A local review needs neither. Missing credentials should block only operations that require them.

## Feature workflow proposal

| Role | Inputs and output | Boundaries |
|---|---|---|
| Coordinator | Scope, acceptance criteria, ownership, final report | Escalate scope changes and unresolved disagreements |
| Implementer | Approved scope to patch and reproduction notes | Sole writer during the first iteration |
| Tester | Acceptance criteria to commands, results and failing example | Report skipped tests separately. Request a writing turn for new tests. |
| Reviewer | Diff and constraints to prioritized findings with evidence | Read-only, independently check the final revision |

Allow direct tester-to-implementer questions where supported. Record decisions and blockers in a short task record so a new session can resume. If direct messaging is unavailable, relay the same record through the coordinator. Start with one repair attempt, then surface unresolved failures. Rerun affected checks after edits. Never treat stale results as passing.

### Example task record

- Task and acceptance criteria
- Branch, base revision and tested revision or diff fingerprint
- Current owner and next action
- Commands, results, skipped checks and remaining risks
- Decisions, blockers and draft PR link if created

Keep transient records out of Git by default. Promote durable decisions into project documentation. Avoid storing transcripts and secrets.

## AI integration sandbox • proposed implementation

Start each disposable ai-dev/<batch> branch from a recorded dev commit. Agents may read dev and staging. Only the developer may update dev, staging or main. Sequentially merge selected feature revisions, run the combined suite in an isolated checkout with disposable services and test data, and report the exact inputs and tested result. Never deploy to shared environments. Preserve original branches. Record conflict resolutions separately, stop on ambiguous intent and rerun checks after changes. A passing result grants no promotion rights. The developer can promote a tested batch or rebuild and retest a subset.

Start locally. Before enabling remote writes, verify a dedicated GitHub App installation, separate commit attribution, no personal credential fallback and server-enforced restrictions on every protected destination. Test manual access separately. Fail closed if isolation cannot be verified.

## Review and decision policy

Open a PR targeting dev for human approval and merge. Support individual feature PRs and combined batch PRs. Proposed default is individual for independent features and combined for dependent changes or shared fixes. Avoid overlapping PRs for the same changes. Keep the source branch until the PR is merged or closed.

Record the PR head, dev base and tested integration revision. Test each proposed change against its target. A passing batch does not certify any subset. Refresh checks after either input changes. Keep integration fixes in the proposed changes.

Handle routine implementation choices independently. Ask the developer before changing architecture, product behavior or making significant tradeoffs. Continue unaffected work while waiting. Build and stabilize the first release manually before using it to develop itself.

## Remaining setup

The [pilot plan](pilot.md) defines the selected sample and seeded defect. A1 will verify installation from a clean clone.

## Product references

[Subagents](https://developers.openai.com/codex/subagents) · [Skills](https://developers.openai.com/codex/skills) · [Plugins](https://developers.openai.com/codex/plugins)

Evaluate a plugin later for distributing reusable workflows. Keep project version pins and local overrides independently testable.
