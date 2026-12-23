# GRC Risk Register — Essential Eight, ISO 27001:2022, NIST CSF 2.0, APRA CPS 234

A small, tested tool that turns YAML risk and control data into an **Excel risk register** and a **board-ready report**.
Built around a fictional 400-staff Melbourne logistics company so the outputs look like real GRC work.

## What it does
- **Risk register**: likelihood × impact (5×5), inherent and residual ratings, owner, treatment, risk-appetite flag (Excel formulas + conditional formatting).
- **Residual risk is honest**: a control only reduces risk as far as the Essential Eight assessment says it is actually implemented.
- **Essential Eight ML1 self-assessment** with evidence notes; ML1 is "achieved" only when all eight strategies are fully in place.
- **Control mapping**: each Essential Eight strategy mapped to ISO/IEC 27001:2022 Annex A controls, NIST CSF 2.0 categories and APRA CPS 234 themes.
- **Third-party (vendor) risk**: weighted security questionnaire → score, tier and follow-up list.

## Run
```bash
pip install -r requirements.txt
pytest -q                  # 13 tests
python -m grc.report       # writes reports/risk_register.xlsx and reports/board_report.md
```

## Files
| Path | Purpose |
|---|---|
| `data/risks.yaml` | risk register input (edit this for a new organisation) |
| `data/controls.yaml` | Essential Eight ↔ ISO 27001 ↔ NIST CSF ↔ CPS 234 mapping |
| `data/assessment.yaml` | ML1 self-assessment with evidence |
| `data/vendor_questionnaire.yaml` | supplier security questionnaire |
| `grc/core.py` | scoring logic (pure functions) |
| `grc/report.py` | Excel + markdown output |

## Notes
- Control summaries are written in plain language for this project; always check the current ASD Essential Eight Maturity Model, ISO/IEC 27001:2022 and APRA CPS 234 for authoritative wording.
- APRA CPS 234 notification timeframes to remember: material incidents within 72 hours; material control weaknesses within 10 business days.
