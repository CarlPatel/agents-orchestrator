# Architecture decision log

Accepted design direction, 2026-12-16. These decisions describe intended behavior. Implementation evidence belongs in the [backlog](backlog.md).

| ID | Decision | Rationale and consequence |
|---|---|---|
| ADR-001 | Pin a Git submodule | Repositories upgrade independently. Setup must initialize the pin. |
| ADR-002 | Use local Codex first | Avoid a hosted scheduler. Verify native capabilities before supporting other runtimes. |
| ADR-003 | Start with Python | Keep setup accessible. Reconsider packaging if interpreter installation becomes a barrier. |
| ADR-004 | Resolve TOML defaults and local overrides | Keep upstream clean. Share one resolver between validation and generation. |
| ADR-005 | Ignore generated files | Avoid stale committed output. Each checkout must rebuild. Sharing override sources is optional. |
| ADR-006 | Require explicit invocation | Preserve ordinary sessions. Test both invocation and non-invocation. |
| ADR-007 | Centralize delegation | Bound agent count. Test peer messages with coordinator relay as fallback. |
| ADR-008 | Serialize writes | Avoid overlapping patches. Give test authors a separate writing turn. |
| ADR-009 | Rebuild batches from dev | Reproduce subsets. Preserve branches backing open PRs and retest after inputs change. |
| ADR-010 | Separate GitHub App identity | Verify author, committer and authenticated actor separately. Never fall back to personal credentials. |
| ADR-011 | Reserve promotion for humans | Agents may propose changes to dev. Enforce denied protected writes independently. |
| ADR-012 | Keep execution local | Test phone access to the Mac independently. Defer cloud parity. |

## Development workflow for this repository

These decisions apply to Agents Orchestrator development. Consumer projects can choose their own review scope and release policies.

| ID | Decision | Rationale and consequence |
|---|---|---|
| ADR-013 | Use `dev` as the default branch until the first stable release | Show current work and direct contributions to integration. Revisit the default at release. |
| ADR-014 | Defer `staging` until separate release validation is needed | Keep `main` for releases and avoid maintaining an idle branch. |
| ADR-015 | Protect `dev` and `main` with PRs, current passing CI and resolved conversations | Block deletion and force pushes. Require zero formal approvals while solo so the developer can merge their own PRs. Keep merges manual and grant no automation bypass. Verify actor restrictions separately before enabling bot writes. |
| ADR-016 | Open one PR per independently reviewable task | Keep review and rollback focused. Future projects may choose broader batches. |
| ADR-017 | Squash task PRs into `dev` and use merge commits for releases into `main` | Keep one integrated commit per task and preserve release ancestry. |
| ADR-018 | Test Python 3.11, 3.13 and 3.14 on PRs targeting `dev` or `main` and pushes to either branch | Cover the minimum and two newer interpreters. Avoid duplicate runs on feature pushes while checking the integrated revision after merge. |

## Milestone 2 pilot

| ID | Decision | Rationale and consequence |
|---|---|---|
| ADR-019 | Use a separate public `CarlPatel/agents-orchestrator-demo` repository | Demonstrate installation from a consumer's perspective. Use disposable clones for testing. |
| ADR-020 | Build a Python shopping cart and pricing engine | Integer cents and standard-library tests make shipping and discount examples deterministic without external services. |
| ADR-021 | Seed an inclusive free-shipping threshold regression with passing application tests (Option B) | Assess whether review catches a missed requirement despite green CI. Keep an independent boundary check outside the reviewed checkout. See the [pilot plan](pilot.md). |

## Configuration v1

The [A2 contract](configuration.md) defines inputs and acceptance examples. A3 implements resolution.

| ID | Decision | Rationale and consequence |
|---|---|---|
| ADR-022 | Require TOML with integer `schema_version = 1` | Select a contract explicitly and reject unsupported versions. |
| ADR-023 | Separate project, role, skill and runtime files | Keep the project entry point small and allow independent named replacements. |
| ADR-024 | Store role instructions as TOML strings with multiline support | Keep responsibilities alongside role metadata. |
| ADR-025 | Pair skill TOML metadata with Markdown instructions | Reuse procedures across roles and runtimes. |
| ADR-026 | Isolate model and reasoning settings per role in runtime configuration | Keep provider-specific values out of reusable roles. |
| ADR-027 | Permit named replacements, additions and explicit role instruction appends | Preserve upstream instructions for narrow customizations. Defer general merging and removal. |
| ADR-028 | Validate strictly and identify the file, field and remedy | Reject ambiguous configuration before generation. |
| ADR-029 | Bound explicit write and delegation permissions by orchestration policy | Keep one writer and coordinator-only delegation independently of overrides. |
| ADR-030 | Support custom roles in the MVP | Projects can add specialists under the same policy without changing the toolkit. |

## A3 resolution and validation

| ID | Decision | Rationale and consequence |
|---|---|---|
| ADR-031 | Use tomllib and jsonschema 4.18 to below 5 | Reuse the v1 schemas and check TOML-specific types before structural validation. |
| ADR-032 | Share an immutable typed result between validation and build | Keep runtime settings separate. Resolve once per invocation and expose no partial configuration on errors. |
| ADR-033 | Ship a Python script in the pinned submodule with optional `--project` | Keep validation available from source. Default to the current project directory. |
| ADR-034 | Collect independent diagnostics with stable codes and source locations | Skip dependent checks when their inputs are invalid. Offer human output, verbose provenance and JSON without exposing configuration contents. |
| ADR-035 | Track definition, replacement and append sources | Recommend appending instructions to retain upstream improvements. Keep complete named replacement available for full control. |
| ADR-036 | Validate offline and read-only | No initialization, repairs, generated output, credential checks or agent invocation. A4 will manage an isolated environment under `.orchestrator-local/`. |
