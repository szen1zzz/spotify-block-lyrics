"""Evaluate raw dependency findings against a narrowly scoped documented assessment."""

import argparse
import ast
import datetime
import json
from pathlib import Path

ADVISORY = "CVE-2026-137940"
ALIAS = "GHSA-rr9w-vmjp-9cg9"
EXPIRY = datetime.date(2027, 1, 26)
ALLOWED = {"Image": {"new"}, "ImageDraw": {"Draw"}, "ImageFont": {"truetype"}}


def reviewed_pillow_usage(source):
    seen = False
    for path in source.rglob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                if any(
                    alias.name == "PIL" or alias.name.startswith("PIL.")
                    for alias in node.names
                ):
                    return False
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(
                "PIL"
            ):
                if node.module != "PIL":
                    return False
                for alias in node.names:
                    if alias.name not in ALLOWED or alias.asname is not None:
                        return False
                seen = True
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                name = node.value.id
                if name in ALLOWED and node.attr not in ALLOWED[name]:
                    return False
    return seen


def evaluate(report, source, today=None):
    today = today or datetime.date.today()
    dependencies = report.get("dependencies")
    if not isinstance(dependencies, list) or not dependencies:
        raise ValueError("The dependency audit did not return a populated report.")
    rejected = []
    accepted = []
    for dependency in dependencies:
        for finding in dependency.get("vulns", []):
            identifiers = {finding.get("id"), *finding.get("aliases", [])}
            exception = (
                dependency.get("name", "").lower() == "pillow"
                and dependency.get("version") == "13.0.0"
                and bool(identifiers & {ADVISORY, ALIAS})
                and not finding.get("fix_versions")
                and today <= EXPIRY
                and reviewed_pillow_usage(source)
            )
            summary = f"{dependency.get('name')} {dependency.get('version')}: {finding.get('id')}"
            (accepted if exception else rejected).append(summary)
    return accepted, rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "src"
    accepted, rejected = evaluate(json.loads(args.report.read_text()), source)
    for item in accepted:
        print("Documented exception, not a fixed vulnerability: " + item)
    for item in rejected:
        print("Unaccepted finding: " + item)
    if rejected:
        return 1
    print(
        "Dependency policy passed. Retain the raw report and consult docs/dependency-exceptions.md."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
