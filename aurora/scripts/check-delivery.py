#!/usr/bin/env python3
"""
aurora/scripts/check-delivery.py

Validates that an Aurora project folder meets the Project Structure Rule
and delivery contracts before the specialist declares delivery complete.

Iron Law 8 (Volt) and Iron Law 3 (Sage, Ada, River, Iris) both require
this script to pass before declaring delivery.

Usage:
    python aurora/scripts/check-delivery.py <project-folder>
    python aurora/scripts/check-delivery.py co2-air-quality/

    # Show all checks including passing ones:
    python aurora/scripts/check-delivery.py --verbose co2-air-quality/

    # Gate at a conformance level (minimal | standard | strict):
    python aurora/scripts/check-delivery.py --level strict co2-air-quality/

Conformance levels:
    minimal   it is a real deliverable on disk (README, device YAML)
    standard  the full delivery contract (sections, secrets, BOM datestamp, structure)
    strict    additionally all human-readable docs are in English

Exit codes:
    0  all checks at the chosen level passed
    1  one or more checks at the chosen level failed
"""

import argparse
import re
import sys
from pathlib import Path
from typing import NamedTuple


BOM_DATESTAMP_PATTERN = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|"
    r"September|October|November|December)\s+\d{4}\b"
    r"|\b\d{4}-\d{2}\b"
)

README_REQUIRED_SECTIONS = [
    "What this does",
    "Installation",
    "Troubleshooting",
    "Recovery",
]

CANONICAL_SUBDIRS = {
    "esphome",
    "automations",
    "scripts",
    "blueprints",
    "packages",
    "dashboards",
    "themes",
    "www",
    "node-red-flows",
    "custom_components",
    "hardware",
}

ALLOWED_ROOT_FILES = {
    "README.md",
    "aurora-project.json",
    "hacs.json",
    "LICENSE",
    ".github",
}

PCB_FILES = [
    "SCHEMATIC.md",
    "PCB-NOTES.md",
    "MANUFACTURING.md",
    "COST-ANALYSIS.md",
    "CERTIFICATION.md",
    "TEST-JIG.md",
]

# Common function words. Words that also occur in English prose or as
# smart home abbreviations (die, den, was, man, men, HA) are left out.
ENGLISH_WORDS = re.compile(
    r"\b(?:the|and|to|of|is|are|for|with|this|that|when|if|your|you|it|"
    r"from|on|in|not|or|as|be|by|at)\b",
    re.IGNORECASE,
)
FOREIGN_WORDS = re.compile(
    r"\b(?:und|der|das|ist|sind|nicht|mit|auf|ein|eine|einen|oder|wird|"
    r"werden|wenn|dem|zu|von|"
    r"och|att|med|som|av|ett|det|från|inte|"
    r"les|des|une|est|pour|dans|avec|"
    r"el|los|las|una|para|por)\b"
    r"|\b\w*[à-öø-ÿ]\w*\b",
    re.IGNORECASE,
)


class CheckResult(NamedTuple):
    name: str
    passed: bool
    message: str
    level: str = "standard"


# Conformance levels, lowest to highest. A project "passes" a level when
# every check at that level and below passes.
#   minimal  - it is a real deliverable on disk (README, device YAML)
#   standard - the full delivery contract (sections, secrets, BOM datestamp, structure)
#   strict   - additionally all human-readable docs are in English
LEVEL_ORDER = {"minimal": 0, "standard": 1, "strict": 2}


def at_or_below(level: str, ceiling: str) -> bool:
    return LEVEL_ORDER[level] <= LEVEL_ORDER[ceiling]


def check_root_readme(project: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    readme = project / "README.md"

    exists = readme.exists()
    results.append(CheckResult(
        "README.md exists",
        exists,
        "OK" if exists else f"MISSING: {readme}",
        level="minimal",
    ))

    if not exists:
        return results

    content = readme.read_text(encoding="utf-8", errors="replace")

    for section in README_REQUIRED_SECTIONS:
        found = section.lower() in content.lower()
        results.append(CheckResult(
            f"README.md section '{section}'",
            found,
            "OK" if found else f"MISSING: '## {section}' heading",
        ))

    return results


def check_esphome(project: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    esphome = project / "esphome"

    if not esphome.exists():
        return results

    for fname in ("INSTALL.md", "TROUBLESHOOTING.md"):
        fpath = esphome / fname
        exists = fpath.exists()
        results.append(CheckResult(
            f"esphome/{fname} exists",
            exists,
            "OK" if exists else f"MISSING: {fpath}",
        ))

    yaml_files = [
        f for f in esphome.glob("*.yaml")
        if f.stem not in ("secrets", "secrets.yaml")
    ]
    has_yaml = len(yaml_files) > 0
    results.append(CheckResult(
        "esphome/ device YAML",
        has_yaml,
        "OK" if has_yaml else "MISSING: no device .yaml file in esphome/",
        level="minimal",
    ))

    secrets_example = esphome / "secrets.yaml.example"
    exists = secrets_example.exists()
    results.append(CheckResult(
        "esphome/secrets.yaml.example exists",
        exists,
        "OK" if exists else f"MISSING: {secrets_example}",
    ))

    return results


def check_hardware(project: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    esphome = project / "esphome"

    # PCB files must NOT be in esphome/ (v1.8.0+ rule)
    if esphome.exists():
        for fname in PCB_FILES:
            wrong = esphome / fname
            if wrong.exists():
                results.append(CheckResult(
                    f"PCB file location: {fname}",
                    False,
                    f"WRONG LOCATION: {fname} is in esphome/ - move to hardware/ (v1.8.0+)",
                ))

    return results


def check_bom(project: Path) -> list[CheckResult]:
    results: list[CheckResult] = []

    candidates = [
        project / "README.md",
        project / "hardware" / "BOM.md",
        project / "esphome" / "BOM.md",
    ]

    for bom_path in candidates:
        if not bom_path.exists():
            continue
        content = bom_path.read_text(encoding="utf-8", errors="replace")

        # Only check files that actually contain a BOM
        has_bom_marker = "bom" in content.lower() or "bill of material" in content.lower()
        has_table = "| " in content
        if not (has_bom_marker and has_table):
            continue

        has_datestamp = bool(BOM_DATESTAMP_PATTERN.search(content))
        label = bom_path.relative_to(project)
        results.append(CheckResult(
            f"BOM datestamp in {label}",
            has_datestamp,
            "OK" if has_datestamp
            else f"MISSING: price datestamp in {label} (format: 'Month YYYY' or 'YYYY-MM')",
        ))
        break

    return results


def check_subdir_structure(project: Path) -> list[CheckResult]:
    results: list[CheckResult] = []

    for item in project.iterdir():
        name = item.name
        if name.startswith(".") and name not in ALLOWED_ROOT_FILES:
            continue
        if item.is_file() and name not in ALLOWED_ROOT_FILES:
            results.append(CheckResult(
                f"Unexpected root file: {name}",
                False,
                f"WRONG LOCATION: {name} at project root - move to canonical subdirectory",
            ))
        elif item.is_dir() and name not in CANONICAL_SUBDIRS and name not in ALLOWED_ROOT_FILES:
            results.append(CheckResult(
                f"Unexpected subdirectory: {name}",
                False,
                f"UNEXPECTED: '{name}' is not a canonical subdirectory per Project Structure Rule",
            ))

    return results


# Human-readable docs that must be English (the Big Five). Paths are
# searched anywhere under the project so hardware/ and esphome/ copies are
# all covered.
HUMAN_DOC_NAMES = ["README.md", "INSTALL.md", "TROUBLESHOOTING.md", "BOM.md", "WIRING.md"]


def _looks_non_english(text: str) -> bool:
    # Strip code so YAML and commands do not skew the count. Comparing
    # against English words keeps a stray name or umlaut from tripping it.
    prose = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.DOTALL)
    return len(FOREIGN_WORDS.findall(prose)) > len(ENGLISH_WORDS.findall(prose))


def check_language(project: Path, allowed: tuple[str, ...] = ()) -> list[CheckResult]:
    """Every human-readable doc must be English per the Language Rule.
    `allowed` names docs the user explicitly requested in another language,
    by file name or by path relative to the project.
    """
    docs = [
        path.relative_to(project)
        for name in HUMAN_DOC_NAMES
        for path in project.rglob(name)
    ]
    if not docs:
        return []

    wrong = sorted(
        doc.as_posix() for doc in docs
        if doc.name not in allowed and doc.as_posix() not in allowed
        and _looks_non_english((project / doc).read_text(encoding="utf-8", errors="replace"))
    )
    return [CheckResult(
        "human docs are in English",
        not wrong,
        "OK" if not wrong
        else f"NOT ENGLISH: {', '.join(wrong)} - Language Rule violation "
             "(if the user explicitly asked for it, pass --allow-non-english FILE)",
        level="strict",
    )]


def run_checks(project_path: str, allow_non_english: tuple[str, ...] = ()) -> tuple[list[CheckResult], bool]:
    project = Path(project_path)

    if not project.exists():
        print(f"ERROR: not found: {project}", file=sys.stderr)
        sys.exit(1)

    if not project.is_dir():
        print(f"ERROR: not a directory: {project}", file=sys.stderr)
        sys.exit(1)

    all_results: list[CheckResult] = []
    all_results.extend(check_root_readme(project))
    all_results.extend(check_esphome(project))
    all_results.extend(check_hardware(project))
    all_results.extend(check_bom(project))
    all_results.extend(check_subdir_structure(project))
    all_results.extend(check_language(project, allow_non_english))

    overall_pass = all(r.passed for r in all_results)
    return all_results, overall_pass


def highest_level_passed(results: list[CheckResult]) -> str | None:
    """The strongest conformance level at which every check passes, or None
    if even minimal fails."""
    best = None
    for level in ("minimal", "standard", "strict"):
        tier = [r for r in results if at_or_below(r.level, level)]
        if tier and all(r.passed for r in tier):
            best = level
        else:
            break
    return best


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate an Aurora project folder against delivery rules."
    )
    parser.add_argument("project", help="Path to the project folder to validate")
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show all checks including passing ones",
    )
    parser.add_argument(
        "--level",
        choices=["minimal", "standard", "strict"],
        default="standard",
        help="Conformance level to gate on (default: standard). The exit code "
             "reflects this level; the report still lists every check.",
    )
    parser.add_argument(
        "--allow-non-english",
        action="append",
        default=[],
        metavar="FILE",
        help="Doc the user explicitly requested in another language "
             "(file name or project-relative path). Repeatable.",
    )
    args = parser.parse_args()

    results, _ = run_checks(args.project, tuple(args.allow_non_english))

    gated = [r for r in results if at_or_below(r.level, args.level)]
    failures = [r for r in gated if not r.passed]
    successes = [r for r in gated if r.passed]
    passed = not failures

    project_label = Path(args.project).resolve()
    print(f"\naurora check-delivery [{args.level}] - {project_label}\n{'-' * 62}")

    if args.verbose:
        for r in successes:
            print(f"  PASS  [{r.level}] {r.name}")

    for r in failures:
        print(f"  FAIL  [{r.level}] {r.name}")
        print(f"        {r.message}")

    total = len(gated)
    failed_count = len(failures)
    best = highest_level_passed(results)
    print(f"{'-' * 62}\n  {total - failed_count}/{total} checks passed at level '{args.level}'")
    print(f"  Highest conformance level reached: {best or 'none (minimal fails)'}")

    if passed:
        print(f"\n  DELIVERY APPROVED - passes '{args.level}'\n")
    else:
        print(f"\n  DELIVERY BLOCKED - {failed_count} check(s) failed at '{args.level}'")
        print("  Fix the issues above, then re-run check-delivery.py.\n")

    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
