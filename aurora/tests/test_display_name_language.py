"""Display names follow the Home Assistant instance language, English as fallback."""
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DEV = REPO / "ha-integration-dev"
STRINGS = sorted(DEV.rglob("strings.json"))
SENSOR_FILES = [
    p for root in (DEV / "templates", DEV / "assets")
    for p in sorted(root.rglob("*.py"))
]


def test_language_rule_covers_display_names():
    rule = (REPO / "aurora" / "SKILL.md").read_text(encoding="utf-8")
    rule = rule.split("### Language Rule for Deliverables")[1].split("### ")[0]
    for marker in ("Display names in Home Assistant", "else English", "translation_key", "default_entity_id"):
        assert marker in rule


@pytest.mark.parametrize("skill", ["home-assistant", "esphome", "ha-integration-dev", "ha-dashboard-design", "node-red"])
def test_skills_state_display_name_rule(skill):
    text = (REPO / skill / "SKILL.md").read_text(encoding="utf-8")
    assert "Display names in Home Assistant use the language of the user's instance" in text


@pytest.mark.parametrize("strings", STRINGS, ids=lambda p: p.parent.name)
def test_template_ships_runtime_english_translation(strings):
    en = strings.parent / "translations" / "en.json"
    assert en.is_file(), "custom integrations load translations/en.json, not strings.json"
    assert json.loads(en.read_text(encoding="utf-8")) == json.loads(strings.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", SENSOR_FILES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_templates_do_not_hardcode_entity_names(path):
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"_attr_name\s*=\s*f?[\"']", text)
    en = path.parent / "translations" / "en.json"
    # Translated errors use translation_key too, together with translation_domain
    error = r"translation_domain\s*=\s*DOMAIN,\s*translation_key\s*=\s*\"([^\"]+)\""
    errors = re.findall(error, text)
    if errors:
        assert set(errors) <= set(json.loads(en.read_text(encoding="utf-8"))["exceptions"])
    keys = re.findall(r"translation_key\s*=\s*\"([^\"]+)\"", re.sub(error, "", text))
    if keys and path.stem in ("sensor", "binary_sensor", "switch"):
        names = json.loads(en.read_text(encoding="utf-8"))["entity"][path.stem]
        assert set(keys) <= set(names)
