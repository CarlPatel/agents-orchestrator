# Agents Orchestrator backlog
16 December 2026 • Planning baseline

Milestone 1 establishes the repository foundation. Runtime features remain planned. IDs are stable so issues, decisions and PRs can refer back to them.

| ID | Status | Work | Depends on | Evidence required to finish |
|---|---|---|---|---|
| P0 | Done | Draft design and backlog | — | [Architecture](architecture.md) and this tracker |
| M1 | Done | Foundation | P0 | Run the README checks locally and confirm hosted CI on the first push |
| P1 | Done | Select pilot and seeded defect | — | Pilot and access assumptions documented |
| A1 | Done | Create project skeleton and sample consumer | P1 | Clean clone resolves pinned submodule |
| A2 | Done | Define role, skill and integration configuration | A1 | Valid and invalid examples with expected diagnostics |
| A3 | Review | Build shared resolver and validate command | A2 | Tests cover override precedence, conflicts and missing inputs |
| A4 | Planned | Implement interactive init and isolated toolkit environment | A3 | Second run preserves comments and values, adding one integration leaves others unchanged |
| A5 | Planned | Generate ignored native files and preview diffs | A3 | Repeat build gives zero diff, unmanaged files survive, local overrides ignored by default and optionally shareable |
| A6 | Planned | Run single-reviewer demo | A4, A5 | Seeded defect found, override followed, original diff unchanged |
| B1 | Planned | Add explicit coordinator, implementer and tester | A6 | One writer, parallel reads, coordinator-only spawning, per-role settings and ordinary sessions unaffected |
| B2 | Planned | Exercise direct communication and fallback | B1 | Same failing example reaches implementer in both modes |
| B3 | Planned | Add bounded repair and resume | B1 | Forced failure stops, resume invalidates stale test results |
| B4 | Planned | Local AI sandbox | B1 | Combine two branches, reproduce interaction failure, resolve and retest without touching dev |
| B5 | Planned | Phone to Mac smoke test | A6 | Launch explicit review remotely, verify host and retrieve result |
| C1 | Planned | Verify GitHub identity and branch rules | P1 | Sandbox demonstrates allowed and denied operations |
| C2 | Planned | Automate sandbox-only merges | B4, C1 | Verify App identity, bot attribution, protected destinations denied and no personal fallback |
| C4 | Planned | Open individual or batch PRs into dev | C2 | Verify both modes, avoid duplicate PRs, invalidate stale checks when base or head moves, preserve open PR branches and require human merge |
| C3 | Deferred | Verify cloud compatibility | A6 | Record checkout, discovery, identity and credential results |
| D1 | Deferred | Read Linear issue | B1 | Scope and acceptance criteria extracted without issue edits |
| D2 | Deferred | Add optional Linear synchronization | D1, C2 | Retry avoids duplicate links and preserves local progress |
| E1 | Planned | Add update and rollback | A6 | Incompatible update restores working version and overrides |
| E2 | Planned | Prepare public release | E1, B3, B4 | License selected, setup and troubleshooting tested from clean clone, version tagged |
| F3 | Deferred | Use stable orchestrator on itself | E2 | Independent installation and repair path verified before first self-hosted task |
| F1 | Idea | Plugin packaging | A6 | Compare installation, version pinning and override behavior |
| F2 | Idea | Parallel writers in isolated worktrees | B3 | Demonstrate conflict handling and final integrated tests |

## Tracking routine

- Move a row from Next to Active when work starts. Record the owner and branch.
- For Blocked work, record the reason and the smallest action that unblocks it.
- Use Review when a patch exists. Mark Done after verification and attach a PR, commit or reproducible result in the log.
- Manage this project manually. Linear support is for consuming projects only.

## Completion log

| Date | ID | Evidence |
|---|---|---|
| 2026-12-16 | P0 | Initial architecture, open decisions, pilot scenario and acceptance checks drafted |
| 2026-12-16 | Scope | Recorded local Python MVP, private overrides, explicit delegation and sandbox-only autonomy |
| 2026-12-16 | Policy | Confirmed read-only dev and staging, disposable batches, human PR approval and escalation boundaries |
| 2026-12-16 | M1 | Python 3.11.4 passed all three foundation tests and the staged whitespace check. Hosted CI pending. |
| 2026-12-16 | M1 | Fresh local clone of `541f685` passed all three README tests on Python 3.11.4 and 3.14.3. `git diff --check 67d808b..541f685` passed. Hosted CI on Python 3.11 and 3.13 awaits the first push. |
| 2026-12-16 | M1 | Developer confirmed both GitHub Actions jobs passed on the first push (`7dd19b9`), covering Python 3.11 and 3.13 on Ubuntu. |
| 2026-12-16 | M1 | Developer confirmed both jobs passed without the Node.js warning after the action upgrades. [PR #1](https://github.com/CarlPatel/agents-orchestrator/pull/1) merged into `dev` at `f6b2417`. |
| 2026-12-16 | Policy | Agreed on [ADR-013 through ADR-017](decisions.md#development-workflow-for-this-repository). GitHub settings verification pending. |
| 2026-12-16 | Policy | Developer reported both rulesets configured and default branch changed to `dev`. [PR #2](https://github.com/CarlPatel/agents-orchestrator/pull/2) squash merged at `d8398c5`. |
| 2026-12-16 | CI | All three tests passed in a disposable clone on Python 3.11.4, 3.13.18 and 3.14.3. Verified the YAML matrix and branch filters for PRs targeting and pushes to `dev` or `main`. Hosted verification and adding the 3.14 required check to both rulesets remain pending. |
| 2026-12-16 | CI | Developer confirmed all three jobs passed and both rulesets were updated. [PR #3](https://github.com/CarlPatel/agents-orchestrator/pull/3) merged into `dev` at `99158c1`. |
| 2026-12-16 | P1 | [Pilot plan](pilot.md) records access assumptions, the public shopping cart demo and an independent check for the seeded shipping defect. See ADR-019 through ADR-021. A1 and A6 execution remain pending. |
| 2026-12-16 | P1 | [PR #4](https://github.com/CarlPatel/agents-orchestrator/pull/4) merged at `b7f0464`. Developer created the pilot and set its default branch to `dev`. |
| 2026-12-16 | A1 | Codex on `codex/a1-sample-consumer` and demo `codex/a1-storefront` (`2f910ec`). A fresh recursive clone with a local mirror resolved `99158c1`. All 10 tests passed on Python 3.11, 3.13 and 3.14. The isolated seeded variant passed the suite on 3.14 while the independent check detected the $5 overcharge. |
| 2026-12-16 | A1 | Anonymous toolkit checkout requested authentication and its GitHub page returned 404. Confirm public access to the toolkit URL and repeat the [clean clone check](pilot.md#a1-verification). Hosted CI pending. |
| 2026-12-16 | A1 | Blocker cleared. Both the original retry and an isolated credential-free recursive clone of local demo `2f910ec` fetched `99158c1` directly from GitHub and matched the gitlink. The previous 404 was not reproducible. All 10 storefront tests passed on Python 3.11, 3.13 and 3.14 with a clean checkout. The independent check distinguished the healthy and seeded variants again. Remote demo branch verification and hosted CI await publication. |
| 2026-12-16 | A1 | [Demo #1](https://github.com/CarlPatel/agents-orchestrator-demo/pull/1) merged at `5ef3809` and [toolkit #5](https://github.com/CarlPatel/agents-orchestrator/pull/5) at `8245179`. All six post-merge CI jobs passed. A fresh anonymous recursive clone of the demo default branch resolved the recorded toolkit pin `99158c1` directly from GitHub. |
| 2026-12-16 | A2 | Codex on `codex/a2-config-schema`. [Contract](configuration.md), ADR-022–030, four structural schemas, two example projects and [18 diagnostic cases](../examples/v1/invalid.toml). Optional structural checks passed with jsonschema 4.26.0. A3 will check semantic diagnostics and resolution. |
| 2026-12-16 | A2 | [PR #6](https://github.com/CarlPatel/agents-orchestrator/pull/6) merged at `5b9dd05` with the reviewed schema and examples unchanged. All three post-merge Python jobs passed. A3 will verify the resolver against the 18 diagnostic cases. |
| 2026-12-16 | A3 | Codex on `codex/a3-resolver`. Implement the shared resolver and validation script against the v1 fixtures. |
| 2026-12-16 | A3 | Shared resolver and [validation command](configuration.md#validation-command) implemented. Disposable checkout checks cover all 18 diagnostic fixtures, independent errors, replacement and append precedence, immutability, offline validation, redaction and exit codes. README installation and minimal validation passed. Hosted CI pending. |
| 2026-12-17 | A3 | [PR #7](https://github.com/CarlPatel/agents-orchestrator/pull/7) follow-up for R1–R4. Reproduced all four findings before fixes. Added six regression tests for links, skill discovery, independent diagnostics and incompatible schemas. In disposable clones, 27 tests and two schema checks passed on each of Python 3.11, 3.13 and 3.14. Second review replayed the CLI failures and verified deterministic JSON and exit codes. Hosted checks pending for the follow-up. |
