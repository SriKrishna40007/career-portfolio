import json, pathlib, re, xml.etree.ElementTree as ET
import importlib.util

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load(mod_path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / mod_path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


feed = load("intel/feed_to_cdb.py", "feed")
cov = load("validation/coverage.py", "cov")


def rules():
    return ET.fromstring((ROOT / "wazuh/local_rules.xml").read_text()).findall("rule")


def test_rules_are_wellformed_unique_and_in_local_range():
    ids = [int(r.get("id")) for r in rules()]
    assert len(ids) == len(set(ids)) and all(100000 <= i <= 120000 for i in ids)


def test_every_rule_has_mitre_description_and_level():
    for r in rules():
        assert r.find("description").text.strip()
        assert r.find("mitre") is not None and r.find("mitre").findall("id"), r.get("id")
        assert 3 <= int(r.get("level")) <= 15


def test_pcre2_patterns_compile_and_match_examples():
    examples = {
        "100100": "powershell.exe -enc SQBFAFgAIAAoAE4AZQB3AC0ATwBiAGoAZQBjAHQAKQA=",
        "100101": "schtasks.exe /create /tn evil /tr calc.exe /sc onlogon",
        "100103": "net.exe user backdoor P@ss123 /add",
        "100105": "vssadmin.exe delete shadows /all /quiet",
    }
    for r in rules():
        cmd = [f for f in r.findall("field") if f.get("name") == "win.eventdata.commandLine"]
        for f in cmd:
            pat = re.compile(f.text.replace("(?i)", ""), re.I)
            if r.get("id") in examples:
                assert pat.search(examples[r.get("id")]), r.get("id")
            assert not pat.search("notepad.exe C:\\notes.txt")


def test_feed_parser_skips_private_dupes_and_junk():
    entries = feed.parse((ROOT / "samples/ipblocklist.txt").read_text().splitlines(), "abusech")
    assert list(entries) == ["198.51.100.23", "203.0.113.77"]
    assert feed.to_cdb(entries) == "198.51.100.23:abusech\n203.0.113.77:abusech\n"


def test_coverage_report():
    import csv
    sim = [r["technique"] for r in csv.DictReader(open(ROOT / "samples/simulation_sample.csv"))]
    rows, pct = cov.coverage(sim, json.loads((ROOT / "samples/alerts_sample.json").read_text()))
    missed = [r["technique"] for r in rows if not r["detected"]]
    assert missed == ["T1136.001"] and pct == 80
