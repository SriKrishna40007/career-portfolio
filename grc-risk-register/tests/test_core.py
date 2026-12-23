import pathlib, pytest
from grc.core import Risk, rating, e8_maturity, ml1_achieved, vendor_score, load_risks, load_yaml, coverage
from grc.report import build

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"


def mk(**kw):
    base = dict(id="T", title="t", asset="a", threat="x", likelihood=3, impact=4, owner="o", treatment="Mitigate")
    base.update(kw); return Risk(**base)


@pytest.mark.parametrize("s,label", [(25, "Extreme"), (20, "Extreme"), (12, "High"), (6, "Medium"), (5, "Low")])
def test_rating_bands(s, label):
    assert rating(s) == label


def test_inherent_and_residual():
    r = mk(control_effectiveness=0.5, controls=["E8-7"])
    assert r.inherent == 12
    assert r.residual() == 6.0


def test_residual_capped_by_real_maturity():
    r = mk(control_effectiveness=0.9, controls=["E8-7", "E8-8"])
    assert r.residual({"E8-7": 0.5, "E8-8": 0.0}) == pytest.approx(12 * 0.75)


def test_validation():
    with pytest.raises(ValueError): mk(likelihood=6)
    with pytest.raises(ValueError): mk(control_effectiveness=1.5)


def test_ml1_needs_all_eight():
    assert not ml1_achieved({f"E8-{i}": 1.0 for i in range(1, 8)})
    assert ml1_achieved({f"E8-{i}": 1.0 for i in range(1, 9)})
    with pytest.raises(ValueError): e8_maturity({"E8-1": {"status": "maybe"}})


def test_vendor_score():
    s, tier, gaps = vendor_score(load_yaml(DATA / "vendor_questionnaire.yaml"))
    assert s == 60 and tier == "Moderate risk" and len(gaps) == 4
    with pytest.raises(ValueError): vendor_score({"questions": [{"q": "x", "weight": 10, "answer": "yes"}]})


def test_every_control_maps_to_all_frameworks():
    controls = load_yaml(DATA / "controls.yaml")["controls"]
    assert len(controls) == 8
    for c in controls:
        assert c["iso27001"] and c["nist_csf"] and c["cps234"], c["id"]
    assert "8.8" in coverage(controls, "iso27001")


def test_sample_data_loads():
    meta, risks = load_risks(DATA / "risks.yaml")
    assert len(risks) == 6 and meta["risk_appetite"] == 12


def test_build_outputs(tmp_path):
    res = build(DATA, tmp_path)
    assert (tmp_path / "risk_register.xlsx").exists()
    text = (tmp_path / "board_report.md").read_text()
    assert "above appetite" in text and res["above_appetite"] >= 1
