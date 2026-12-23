import json, pathlib, importlib.util
ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_ca", ROOT / "validator/check_ca.py")
ca = importlib.util.module_from_spec(spec); spec.loader.exec_module(ca)


def load(n): return json.loads((ROOT / "samples" / n).read_text())


def test_good_baseline_has_no_findings():
    assert ca.check(load("ca_policies_good.json"), "bg-1") == []


def test_weak_tenant_findings():
    f = ca.check(load("ca_policies_weak.json"))
    text = " | ".join(x["finding"] for x in f)
    sev = [x["severity"] for x in f]
    assert "report-only" in text
    assert "Legacy authentication is not blocked" in text
    assert "Global Administrators" in text
    assert "lock-out" in text
    assert "disabled" in text
    assert sev.count("HIGH") == 3


def test_missing_breakglass_exclusion_flagged():
    p = load("ca_policies_good.json")
    p[0]["Conditions"]["Users"]["ExcludeGroups"] = []
    assert any("break-glass" in x["finding"] for x in ca.check(p, "bg-1"))


def test_cli_exit_codes(capsys):
    assert ca.main([str(ROOT / "samples/ca_policies_good.json")]) == 0
    assert ca.main([str(ROOT / "samples/ca_policies_weak.json")]) == 1
