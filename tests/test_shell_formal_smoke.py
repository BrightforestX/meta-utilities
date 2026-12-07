"""Shell + formal verification smokes (Midspiral YAML, Quint typecheck).

These complement pytest unit/contract tests and match docs/formal-validation-midspiral-quint.md.
"""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_verify_midspiral_rules_both_yaml_rules():
    script = ROOT / "scripts" / "verify_midspiral_rules.sh"
    for rule in (
        ROOT / "formal" / "midspiral" / "rule-sandbox-lifecycle.yaml",
        ROOT / "formal" / "midspiral" / "rule-claim-check.yaml",
    ):
        out = subprocess.check_output(["bash", str(script), str(rule)], text=True)
        assert "MIDSPIRAL_OK" in out


def test_formal_quint_smoke_accepts_counter_module():
    script = ROOT / "scripts" / "formal_midspiral_quint_smoke.sh"
    counter = ROOT / "formal" / "quint" / "counter.qnt"
    out = subprocess.check_output(["bash", str(script), str(counter)], text=True)
    assert "FORMAL_SMOKE_OK" in out


def test_verify_quint_specs_all_qnt_files():
    script = ROOT / "scripts" / "verify_quint_specs.sh"
    out = subprocess.check_output(["bash", str(script)], text=True, timeout=180)
    assert "QUINT_SPECS_OK" in out