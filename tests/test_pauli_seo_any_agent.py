import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "pauli_seo.py"
SCHEMA = ROOT / "schemas" / "agent-audit.schema.json"
CONTRACT = ROOT / "ANY_AGENT.md"


def test_any_agent_contract_files_exist():
    assert CLI.is_file()
    assert SCHEMA.is_file()
    assert CONTRACT.is_file()


def test_plan_is_machine_readable_without_network_or_credentials():
    result = subprocess.run(
        [sys.executable, str(CLI), "plan", "https://example.com"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(result.stdout)
    assert payload["repo"] == "executiveusa/pauli-claude-seo"
    assert payload["url"] == "https://example.com"
    assert "doctor" in payload["universal_baseline"]
    assert "technical" in payload["recommended_specialists"]
    assert "local" in payload["recommended_specialists"]
    assert "sxo" in payload["recommended_specialists"]


def test_schema_preserves_evidence_states_and_receipt():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    assert schema["properties"]["receipt"]
    finding = schema["$defs"]["finding"]
    states = finding["properties"]["evidence_status"]["enum"]
    assert states == ["VERIFIED", "CLIENT_STATED", "INFERRED", "UNKNOWN"]


def test_icm_gate_contract_is_strict():
    text = CONTRACT.read_text(encoding="utf-8")
    assert "only `PASS` or `BLOCK`" in text
    assert "`PARTIAL` is never a gate outcome" in text
