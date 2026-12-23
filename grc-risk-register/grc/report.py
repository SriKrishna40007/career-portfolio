"""Build the Excel risk register and a markdown board report."""
from __future__ import annotations
import argparse, datetime as dt, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule
from .core import load_risks, load_yaml, e8_maturity, ml1_achieved, vendor_score, rating, coverage

FILLS = {"Extreme": "C00000", "High": "FF6600", "Medium": "FFC000", "Low": "70AD47"}


def build(data_dir: pathlib.Path, out_dir: pathlib.Path) -> dict:
    meta, risks = load_risks(data_dir / "risks.yaml")
    controls = load_yaml(data_dir / "controls.yaml")["controls"]
    mat = e8_maturity(load_yaml(data_dir / "assessment.yaml"))
    vq = load_yaml(data_dir / "vendor_questionnaire.yaml")
    vs, tier, vgaps = vendor_score(vq)
    appetite = meta["risk_appetite"]
    out_dir.mkdir(parents=True, exist_ok=True)

    wb = Workbook(); ws = wb.active; ws.title = "Risk Register"
    hdr = ["ID", "Title", "Asset", "Threat", "Likelihood", "Impact", "Inherent", "Inherent rating",
           "Mapped E8 controls", "Residual", "Residual rating", "Above appetite", "Owner", "Treatment"]
    ws.append(hdr)
    for i, r in enumerate(risks, start=2):
        res = r.residual(mat)
        ws.append([r.id, r.title, r.asset, r.threat, r.likelihood, r.impact, f"=E{i}*F{i}", rating(r.inherent),
                   ", ".join(r.controls) or "None", res, rating(res), f'=IF(J{i}>{appetite},"YES","no")', r.owner, r.treatment])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864")
    for col in ("H", "K"):
        for label, color in FILLS.items():
            ws.conditional_formatting.add(f"{col}2:{col}{len(risks)+1}",
                CellIsRule(operator="equal", formula=[f'"{label}"'], fill=PatternFill("solid", fgColor=color)))
    for col, w in zip("ABCDEFGHIJKLMN", [8, 40, 22, 50, 10, 8, 9, 13, 18, 9, 13, 12, 18, 11]):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")

    e8 = wb.create_sheet("Essential Eight")
    e8.append(["Control", "Name", "ML1 requirement (summary)", "Status score", "ISO 27001:2022", "NIST CSF 2.0", "CPS 234"])
    for c in controls:
        e8.append([c["id"], c["name"], c["ml1"], mat.get(c["id"], 0), ", ".join(c["iso27001"]), ", ".join(c["nist_csf"]), ", ".join(c["cps234"])])
    e8.append(["", "Overall ML1 score", "", f"=AVERAGE(D2:D{len(controls)+1})"])
    for c in e8[1]: c.font = Font(bold=True)

    v = wb.create_sheet("Vendor Risk")
    v.append(["Question", "Weight", "Answer"])
    for q in vq["questions"]: v.append([q["q"], q["weight"], q["answer"]])
    v.append(["Score", f'=SUMPRODUCT(B2:B{len(vq["questions"])+1},--(C2:C{len(vq["questions"])+1}="yes"))+0.5*SUMPRODUCT(B2:B{len(vq["questions"])+1},--(C2:C{len(vq["questions"])+1}="partial"))'])
    wb.save(out_dir / "risk_register.xlsx")

    above = [r for r in risks if r.residual(mat) > appetite]
    lines = [f"# Cyber risk report — {meta['organisation']}", f"_Generated {dt.date.today().isoformat()}_", "",
             "## Headline",
             f"- {len(risks)} risks assessed; **{len(above)} above appetite** (residual > {appetite}).",
             f"- Essential Eight Maturity Level 1 achieved: **{'Yes' if ml1_achieved(mat) else 'No'}** "
             f"(average implementation {sum(mat.values())/len(mat):.0%}).",
             f"- Vendor {vq['vendor']}: {vs:.0f}/100 — **{tier}**.", "",
             "## Risks above appetite", "| ID | Risk | Inherent | Residual | Owner |", "|---|---|---|---|---|"]
    for r in sorted(above, key=lambda r: -r.residual(mat)):
        lines.append(f"| {r.id} | {r.title} | {r.inherent} ({rating(r.inherent)}) | {r.residual(mat)} ({rating(r.residual(mat))}) | {r.owner} |")
    lines += ["", "## Essential Eight gaps"]
    for c in controls:
        if mat.get(c["id"], 0) < 1:
            lines.append(f"- **{c['id']} {c['name']}** — {'partial' if mat[c['id']] else 'not implemented'}")
    lines += ["", "## Vendor follow-ups"] + [f"- {g}" for g in vgaps]
    lines += ["", "## ISO 27001:2022 Annex A controls supported by the Essential Eight"]
    for ref, ids in coverage(controls, "iso27001").items():
        lines.append(f"- {ref}: {', '.join(ids)}")
    (out_dir / "board_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"risks": len(risks), "above_appetite": len(above), "vendor_score": vs}


def main():
    ap = argparse.ArgumentParser(description="Generate the risk register and board report")
    ap.add_argument("--data", default="data"); ap.add_argument("--out", default="reports")
    a = ap.parse_args()
    print(build(pathlib.Path(a.data), pathlib.Path(a.out)))


if __name__ == "__main__":
    main()
