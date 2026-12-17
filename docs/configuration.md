# Configuration schema v1

The shared resolver uses [structural schemas](../schemas/v1) and [examples](../examples/v1). It does not install files, run a reviewer or enable remote operations.

## Files and types

Read UTF-8 TOML with Python 3.11+ `tomllib`. Apply the corresponding JSON Schema Draft 2020-12 document to each parsed table. Reject unsupported TOML types before conversion. In particular, `1.0` and `true` cannot stand in for integer `1`. Keep multiline instructions as text. Every table is closed except for the named entries described below. All text must contain a non-whitespace character.

The shared root is `.orchestrator/defaults/`. The project root is `.orchestrator-local/`, ignored by default. Paths below are relative to those roots. Only the project supplies `config.toml`. The required version there governs all files. Directories for optional definitions may be absent. Broken directory links are errors. Skill discovery ignores ordinary files alongside skill directories and checks each directory for both required files.

| Path | Contract |
|---|---|
| [config.toml](../schemas/v1/config.json) | Required project file. The minimum is `schema_version = 1`. |
| [roles/<name>.toml](../schemas/v1/role.json) | Complete role definition. |
| [skills/<name>/skill.toml](../schemas/v1/skill.json) | Complete skill metadata paired with nonblank UTF-8 `instructions.md` in the same directory. |
| [runtimes/codex.toml](../schemas/v1/runtimes/codex.json) | Optional Codex settings, separate from reusable definitions. |

Names for roles and skills match the full ASCII expression `[a-z][a-z0-9-]*`. The declared name must equal its filename stem or skill directory. No case folding or aliases. Roles and skills have separate namespaces. Never follow a definition outside its source root.

## Project tables

All tables are optional. A missing integration table selects no integration. Use the section itself to opt in. No `enabled` switch or credentials are accepted. Selection describes configuration only. Local review requires neither integration nor authentication. Linear operations remain deferred.

| Table | Fields |
|---|---|
| `project` | Required text `name` when present. |
| `github` | Optional text `pr_base`, `branch_prefix`, `sandbox_prefix` and boolean `draft`. Defaults for a present section are `dev`, `codex/`, `ai-dev/` and `true` respectively. |
| `linear` | Required text `team`. |
| `role_instructions.<name>` | Required text `append` targeting a resolved role. |

Schema defaults are annotations. The resolver supplies them only for selected sections. Remote operations must independently check branch validity, protected destinations and identity before any write.

## Roles, skills and policy

Each role requires `name`, text `description`, text `instructions`, an ordered array `skills` of unique skill names (possibly empty), and both booleans `permissions.write` and `permissions.delegate`. Use TOML multiline strings for longer instructions. Skill metadata requires only `name` and text `description`.

| Role | May request write | May request delegation |
|---|---|---|
| coordinator | No | Yes |
| implementer | Yes | No |
| tester, reviewer | No | No |
| custom role | Yes | No |

These are ceilings. Reject requests exceeding them, including replacements. Multiple roles may be eligible to write, but only the current owner may write. A tester needing edits requests a separate writing turn through the coordinator. Configuration grants no runtime privileges. The runtime must enforce explicit invocation, exclusive ownership and coordinator-only delegation before execution. Instructions cannot relax these limits.

The Codex file requires a `roles` table. Each `roles.<name>` entry supplies at least one of `model` and `reasoning_effort`, both text. Omitted settings use the runtime default. Model availability and supported effort values belong to the runtime adapter. Do not put either key in a shared role definition.

## Resolution order

1. Parse each layer separately and check complete definitions. Reject duplicate names within a layer, reporting both paths before filename mismatch errors. Duplicate TOML keys are syntax errors.
2. Load shared roles, skills and runtime entries. A project entry of the same kind and name replaces the whole entry, including both files of a skill or the entire runtime role table. A new name adds an entry. A role replacement leaves its separately named runtime entry intact. No implicit field merge, list concatenation, inheritance or removal.
3. Check permission ceilings and resolve skill references, runtime role names and instruction targets against the final names. Reject missing references. An override cannot borrow missing required fields from defaults.
4. For each append, combine the final role instructions and appended text with one blank line. Strip trailing newlines from the former and leading newlines from the latter before joining with two LF characters. Always start from source so repeated resolution appends once. Preserve other whitespace.

## Acceptance examples

Treat [defaults](../examples/v1/defaults) as a small synthetic shared layer. Select one project directory at a time. These files are fixtures, never generated consumer output.

- [Minimal](../examples/v1/minimal/config.toml) keeps the shared reviewer, review skill and medium effort unchanged. No integrations are selected.
- [Storefront](../examples/v1/storefront/config.toml) selects GitHub and Linear, replaces the reviewer, appends the threshold instruction once, and adds a pricing specialist and boundary skill. The reviewer uses high effort and the runtime's default model. The specialist model is a placeholder. Removing the Linear table leaves GitHub unchanged.
- For the A6 customization exercise, use only the version and reviewer append table against the same shared definitions for both runs, omitting the append on the first run. Keep the project override private.

[Invalid cases](../examples/v1/invalid.toml) each change one project file independently. The expected diagnostic includes the relative file path, dotted field (zero-based array indices, `$` for file-level errors), stable code and actionable message. Report the layer so matching filenames are unambiguous. Never echo raw input values or secret material. More than one diagnostic may apply. Each listed diagnostic must be present.

For example, in the project layer:

```text
roles/reviewer.toml permissions.write [type] Expected a boolean. Use true or false.
```

The parse, TOML type and structural phases are per-file checks. The resolve cases specify A3 behavior across files and policy. Report independent references and permission violations even when another field in the same file is invalid. Never return a partial configuration. Stop before generation on errors.

### Check the fixtures

Follow the [development setup](../README.md#develop-locally). The structural checks validate the schema documents and the examples. The main suite applies each diagnostic fixture to a fresh copy of the storefront inputs and checks the resolver output.

## Validation command

Run `python .orchestrator/scripts/validate.py` from the consumer root or pass `--project PATH`. The script always uses its own toolkit checkout for shared defaults and schemas. The included defaults provide a review skill and reviewer. The synthetic fixture defaults are separate test data.

Prefer appending when you want to keep upstream behavior. For example, put this in `.orchestrator-local/config.toml`:

```toml
schema_version = 1

[role_instructions.reviewer]
append = "Include a boundary table for any pricing change."
```

For complete control, supply a full `.orchestrator-local/roles/reviewer.toml`. A replacement stops inheriting upstream changes to that role. If both are supplied, the append applies to the replacement.

By default the command prints a summary on success or diagnostics on standard error. Use `--verbose` for definition history, including replacement and append paths. Use `--json` for a single JSON object on standard output. Combine the flags for JSON provenance. Success includes `valid`, `schema_version`, `counts`, an empty `errors` list and optional `sources`. Failure includes `valid = false` and `errors` with layer, path, field, code and message. CLI usage errors use argparse's standard error output.

| Exit | Meaning |
|---|---|
| 0 | Valid configuration |
| 1 | Invalid or incomplete project inputs |
| 2 | Invalid command arguments |
| 3 | Operational failure such as unavailable dependencies or unreadable or incompatible toolkit schemas |

The shared Python API is `agents_orchestrator.config.resolve(project, toolkit=checkout)`, with both paths supplied as `pathlib.Path` objects. Pass a trusted source checkout. A successful call returns immutable `ResolvedConfig` data. Invalid configuration raises `InvalidConfig` with ordered diagnostics and no partial result. Validation neither reads integration credentials nor calls services, invokes agents or generates output. A valid result says nothing about remote access, model availability or runtime enforcement.
