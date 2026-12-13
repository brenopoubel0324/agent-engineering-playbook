"""Compare a fixed set of accepted behaviors with evidence for one file."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key: {key!r}")
        obj[key] = value
    return obj


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def require_fields(obj, fields, label):
    if not isinstance(obj, dict) or set(obj) != set(fields):
        raise ValueError(f"{label} requires exactly {', '.join(fields)}")


def require_text(value, label):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError(f"{label} must be nonempty, printable text")


def scope_digest(scope):
    """Bind a report to the cut, IDs and wording, independent of JSON layout."""
    require_fields(scope, ("cut", "checks"), "scope")
    require_text(scope["cut"], "scope cut")
    checks = scope["checks"]
    if not isinstance(checks, dict) or not checks:
        raise ValueError("checks must be a nonempty object")
    for name, behavior in checks.items():
        require_text(name, "check ID")
        require_text(behavior, "behavior")
    canonical = json.dumps(
        scope, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def review(scope, report, digest):
    expected = scope_digest(scope)
    require_fields(
        report, ("cut", "scope_sha256", "revision", "observations"), "report"
    )
    require_text(report["cut"], "report cut")
    require_text(report["revision"], "revision")
    require_text(report["scope_sha256"], "scope_sha256")
    if not re.fullmatch(r"[a-f0-9]{64}", report["scope_sha256"]):
        raise ValueError("scope_sha256 needs a lowercase SHA-256 digest")
    if scope["cut"] != report["cut"]:
        return [("cut", "MISMATCH", f"Expected {scope['cut']}, got {report['cut']}")]
    if expected != report["scope_sha256"]:
        return [
            ("scope", "MISMATCH", "Accepted behaviors differ from the report scope.")
        ]

    checks, observations = scope["checks"], report["observations"]
    if not isinstance(observations, dict) or observations.keys() - checks.keys():
        raise ValueError("observations must map known check IDs to evidence")

    rows = []
    for name, behavior in checks.items():
        if name not in observations:
            rows.append((name, "MISSING", behavior))
            continue
        item = observations[name]
        require_fields(item, ("sha256", "result", "note"), name)
        for key, value in item.items():
            require_text(value, f"{name}.{key}")
        if not re.fullmatch(r"[a-f0-9]{64}", item["sha256"]):
            raise ValueError(f"{name} needs a lowercase SHA-256 digest")
        if item["result"] not in ("pass", "fail"):
            raise ValueError(f"{name} needs a pass or fail result")
        if item["sha256"] != digest:
            rows.append((name, "STALE", behavior))
        else:
            rows.append((name, item["result"].upper(), item["note"]))

    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scope-digest", action="store_true", help="print the scope hash only"
    )
    parser.add_argument("scope", type=Path)
    parser.add_argument("report", type=Path, nargs="?")
    parser.add_argument("artifact", type=Path, nargs="?")
    paths = parser.parse_args(argv)
    if paths.scope_digest and (paths.report or paths.artifact):
        parser.error("--scope-digest accepts only a scope file")
    if not paths.scope_digest and not (paths.report and paths.artifact):
        parser.error("provide a scope, report and artifact")
    try:
        scope = read_json(paths.scope)
        if paths.scope_digest:
            print(scope_digest(scope))
            return 0
        report = read_json(paths.report)
        with paths.artifact.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        rows = review(scope, report, digest)
    except (ValueError, OSError, RecursionError) as exc:
        print(f"INVALID {exc}", file=sys.stderr)
        return 2

    print(f"{report['revision']}  sha256={digest}")
    for name, status, detail in rows:
        print(f"{status:<8} {name}  {detail}")
    if any(status != "PASS" for _, status, _ in rows):
        print("HOLD")
        return 1
    print("COVERED")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
