"""Tests for the expanded check-delivery.py: conformance levels and the
English-docs check.

check-delivery.py is hyphen-named, so it is loaded by path via importlib.
Fixture projects are built in tmp_path so the test is hermetic.
"""
import importlib.util
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "aurora" / "scripts" / "check-delivery.py"

_spec = importlib.util.spec_from_file_location("check_delivery", SCRIPT_PATH)
cd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cd)


def make_minimal(root: Path):
    """A project that should reach 'minimal' but not 'standard'."""
    (root / "README.md").write_text(f"# Thing\n\nA thing.\n", encoding="utf-8")
    esphome = root / "esphome"
    esphome.mkdir()
    (esphome / "thing.yaml").write_text("esphome:\n  name: thing\n", encoding="utf-8")


def add_standard(root: Path):
    """Upgrade a minimal project to satisfy the standard checks."""
    (root / "README.md").write_text(
        f"# Thing\n\n"
        "## What this does\nx\n## Installation\nx\n"
        "## Troubleshooting\nx\n## Recovery\nx\n",
        encoding="utf-8",
    )
    esphome = root / "esphome"
    for fname in ("INSTALL.md", "TROUBLESHOOTING.md"):
        (esphome / fname).write_text(f"# {fname}\n", encoding="utf-8")
    (esphome / "secrets.yaml.example").write_text("wifi_ssid: x\n", encoding="utf-8")


class TestConformanceLevels:
    def test_minimal_project_passes_minimal(self, tmp_path):
        make_minimal(tmp_path)
        results, _ = cd.run_checks(str(tmp_path))
        assert cd.highest_level_passed(results) == "minimal"

    def test_minimal_project_fails_standard(self, tmp_path):
        make_minimal(tmp_path)
        results, _ = cd.run_checks(str(tmp_path))
        gated = [r for r in results if cd.at_or_below(r.level, "standard")]
        assert not all(r.passed for r in gated)

    def test_full_project_passes_standard(self, tmp_path):
        make_minimal(tmp_path)
        add_standard(tmp_path)
        results, _ = cd.run_checks(str(tmp_path))
        assert cd.highest_level_passed(results) in ("standard", "strict")

    def test_missing_readme_reaches_no_level(self, tmp_path):
        (tmp_path / "esphome").mkdir()
        results, _ = cd.run_checks(str(tmp_path))
        assert cd.highest_level_passed(results) is None


GERMAN = (
    "# Sensor\n\n## What this does\nDas Gerät misst die Temperatur und sendet sie.\n"
    "## Installation\nDie Datei wird mit dem Add-on auf das Gerät geladen.\n"
    "## Troubleshooting\nWenn das nicht geht, ist der Pin falsch.\n"
    "## Recovery\nDas Gerät neu flashen.\n"
)


class TestLanguage:
    def test_non_english_doc_fails_strict(self, tmp_path):
        (tmp_path / "README.md").write_text(GERMAN, encoding="utf-8")
        results = cd.check_language(tmp_path)
        assert not results[0].passed
        assert results[0].level == "strict"
        assert "README.md" in results[0].message

    def test_explicitly_requested_doc_is_allowed(self, tmp_path):
        (tmp_path / "README.md").write_text(GERMAN, encoding="utf-8")
        assert cd.check_language(tmp_path, ("README.md",))[0].passed

    def test_exception_covers_only_the_named_doc(self, tmp_path):
        for name in ("README.md", "INSTALL.md"):
            (tmp_path / name).write_text(GERMAN, encoding="utf-8")
        result = cd.check_language(tmp_path, ("README.md",))[0]
        assert not result.passed and "README.md" not in result.message

    def test_all_english_passes(self, tmp_path):
        make_minimal(tmp_path)
        add_standard(tmp_path)
        assert all(r.passed for r in cd.check_language(tmp_path))

    def test_names_and_code_do_not_trigger(self):
        assert not cd._looks_non_english(
            "HA by Löfgren: place the sensor in the `Küche` and restart HA.\n"
            "```yaml\nname: Das ist der Sensor und mit\n```\n"
        )

    @pytest.mark.parametrize("text", [
        "Starte das Gerät neu, wenn der Sensor nicht antwortet.",
        "Återställ enheten när den slutar svara helt.",
    ])
    def test_non_english_detected(self, text):
        assert cd._looks_non_english(text)


class TestGatingHelper:
    def test_at_or_below_ordering(self):
        assert cd.at_or_below("minimal", "standard")
        assert cd.at_or_below("standard", "strict")
        assert not cd.at_or_below("strict", "standard")
