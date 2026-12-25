"""The integration skill follows the official Integration Quality Scale.

Source of truth: https://contributors.home-assistant.io/core/quality-scale/
When the official rules change, update the reference and RULES together.
"""
import ast
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DEV = REPO / "ha-integration-dev"
MASTER = "https://contributors.home-assistant.io/core/quality-scale/"
REFERENCE = DEV / "references" / "quality-scale.md"
TEMPLATES = sorted(p.parent for p in DEV.glob("**/templates/*/manifest.json"))
PLATFORMS = {
    "binary_sensor", "conversation", "media_player", "sensor", "switch",
}
DOCS = sorted(DEV.rglob("*.md")) + [REPO / "home-assistant/references/custom-components.md"]

RULES = {
    "Bronze": """action-setup appropriate-polling brands common-modules config-flow
        config-flow-test-coverage dependency-transparency docs-actions docs-conditions
        docs-high-level-description docs-installation-instructions docs-removal-instructions
        docs-triggers entity-event-setup entity-unique-id has-entity-name runtime-data
        test-before-configure test-before-setup unique-config-entry""",
    "Silver": """action-exceptions config-entry-unloading docs-configuration-parameters
        docs-installation-parameters entity-unavailable integration-owner log-when-unavailable
        parallel-updates reauthentication-flow test-coverage""",
    "Gold": """devices diagnostics discovery discovery-update-info docs-data-update docs-examples
        docs-known-limitations docs-supported-devices docs-supported-functions
        docs-troubleshooting docs-use-cases dynamic-devices entity-category entity-device-class
        entity-disabled-by-default entity-translations exception-translations icon-translations
        reconfiguration-flow repair-issues stale-devices""",
    "Platinum": "async-dependency inject-websession strict-typing",
}


def _name(path):
    return str(path.relative_to(REPO))


def _functions(tree):
    return {
        node.name: node for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


@pytest.mark.parametrize("tier", RULES)
def test_reference_lists_all_rules_in_their_tier(tier):
    section = REFERENCE.read_text(encoding="utf-8").split(f"### {tier} (")[1].split("\n## ")[0].split("\n### ")[0]
    assert re.findall(r"^\| `([a-z-]+)` \|", section, re.M) == RULES[tier].split()
    assert section.startswith(f"{len(RULES[tier].split())} rules)")


def test_official_documentation_is_named_as_source_of_truth():
    for path in (REFERENCE, DEV / "SKILL.md"):
        text = path.read_text(encoding="utf-8")
        assert MASTER in text
        assert "source of truth" in text


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda p: p.name)
def test_template_manifest_is_custom(path):
    assert json.loads((path / "manifest.json").read_text(encoding="utf-8"))["quality_scale"] == "custom"


@pytest.mark.parametrize("path", DOCS, ids=_name)
def test_docs_never_declare_a_tier_for_custom_integrations(path):
    text = path.read_text(encoding="utf-8")
    if path.name == "publishing.md":  # The core contribution example
        text = text.split("## Home Assistant Core Contribution")[0]
    assert not re.search(r'"quality_scale":\s*"(?!custom")', text)


@pytest.mark.parametrize("path", DOCS, ids=_name)
def test_docs_examples_follow_the_rules(path):
    blocks = re.findall(r"```python\n(.*?)```", path.read_text(encoding="utf-8"), re.S)
    for block in blocks:
        code = "\n".join(line.split("#")[0] for line in block.splitlines())
        assert not re.search(r"hass\.data(\[|\.setdefault\(|\.get\()DOMAIN", code), "runtime-data"
        assert "ClientSession()" not in code, "inject-websession"
        assert not re.search(r'(CONF_SCAN_INTERVAL|"scan_interval"),', code), "appropriate-polling"
        setup = re.search(r"async def async_setup_entry\(.*?(?=\n(?:async )?def |\n@|\nclass |\Z)", code, re.S)
        assert not setup or "services.async_register(" not in setup[0], "action-setup"


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda p: p.name)
def test_template_code_follows_the_rules(path):
    source = {p.stem: p.read_text(encoding="utf-8") for p in path.glob("*.py")}
    trees = {name: ast.parse(text) for name, text in source.items()}
    everything = "\n".join(source.values())

    assert "hass.data" not in everything, "runtime-data"
    assert "entry.runtime_data = " in source["__init__"], "runtime-data"
    assert "ClientSession()" not in everything, "inject-websession"
    assert "CONF_SCAN_INTERVAL" not in everything, "appropriate-polling"
    assert "async_unload_entry" in _functions(trees["__init__"]), "config-entry-unloading"

    flow = source["config_flow"]
    assert "_abort_if_unique_id_configured" in flow or "_async_abort_entries_match" in flow, "unique-config-entry"
    if "ConfigEntryAuthFailed" in everything:
        assert "async_step_reauth" in flow, "reauthentication-flow"

    for platform in PLATFORMS & source.keys():
        assert re.search(r"^PARALLEL_UPDATES = \d", source[platform], re.M), f"parallel-updates: {platform}"

    setup = ast.unparse(_functions(trees["__init__"])["async_setup_entry"])
    assert "async_register(hass" not in setup or path.name == "webhook-integration"
    assert "services" not in setup, "action-setup"


@pytest.mark.parametrize("path", TEMPLATES, ids=lambda p: p.name)
def test_every_config_field_is_described(path):
    steps = json.loads((path / "strings.json").read_text(encoding="utf-8"))["config"]["step"]
    for name, step in steps.items():
        assert step.get("data", {}).keys() == step.get("data_description", {}).keys(), name
