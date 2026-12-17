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
