"""Validate from a pinned source checkout without installing or writing to it."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

TOOLKIT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(TOOLKIT / "src"))


def report(args, result, status):
    if args.json:
        print(json.dumps(result, sort_keys=True))
    elif status:
        for error in result["errors"]:
            line = "{layer}/{path} {field} [{code}] {message}".format(**error)
            print(line.encode("unicode_escape").decode("ascii"), file=sys.stderr)
    else:
        print("Configuration valid (schema v1)")
        for key, count in result["counts"].items():
            print(f"  {key}: {count}")
        for key, sources in result.get("sources", {}).items():
            for source in sources:
                print(f"  {key}: " + "{action} {layer}/{path}".format(**source))
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", type=Path, default=Path("."),
                        help="consumer root (default: current directory)")
    parser.add_argument("--json", action="store_true", help="emit one JSON object")
    parser.add_argument("--verbose", action="store_true", help="show definition sources")
    args = parser.parse_args()
    try:
        from agents_orchestrator.config import InvalidConfig, resolve
        from agents_orchestrator.config.validation import IncompatibleSchema
    except ImportError:
        return operation_error(args, "Check toolkit dependencies. Install the project in a virtual environment.")

    try:
        config = resolve(args.project, toolkit=TOOLKIT)
    except InvalidConfig as exc:
        return report(args, {"valid": False, "errors": [asdict(e) for e in exc.errors]}, 1)
    except IncompatibleSchema as exc:
        return operation_error(args, "Restore the v1 schema from the matching toolkit revision.", exc.path)
    except (OSError, RuntimeError, ValueError):
        return operation_error(args, "Could not read the project or toolkit. Check paths, permissions and schemas.")

    result = {
        "valid": True, "schema_version": config.schema_version, "errors": [],
        "counts": {"roles": len(config.roles), "skills": len(config.skills),
                   "integrations": len(config.integrations)},
    }
    if args.verbose:
        result["sources"] = {
            key: [asdict(s) for s in history]
            for key, history in sorted(config.sources.items())
        }
    return report(args, result, 0)


def operation_error(args, message, path="."):
    error = {"layer": "toolkit", "path": path, "field": "$", "code": "operation", "message": message}
    return report(args, {"valid": False, "errors": [error]}, 3)


if __name__ == "__main__":
    sys.exit(main())
