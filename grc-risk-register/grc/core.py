"""Risk scoring, Essential Eight maturity and vendor risk logic (pure functions, easy to test)."""
from __future__ import annotations
from dataclasses import dataclass, field
import yaml

STATUS_SCORE = {"implemented": 1.0, "partial": 0.5, "not_implemented": 0.0}
ANSWER_SCORE = {"yes": 1.0, "partial": 0.5, "no": 0.0}


def rating(score: float) -> str:
    """5x5 matrix banding."""
    if score >= 20: return "Extreme"
    if score >= 12: return "High"
    if score >= 6: return "Medium"
    return "Low"


@dataclass
class Risk:
    id: str; title: str; asset: str; threat: str
    likelihood: int; impact: int; owner: str; treatment: str
    controls: list[str] = field(default_factory=list)
    control_effectiveness: float = 0.0

    def __post_init__(self):
        for n in ("likelihood", "impact"):
            v = getattr(self, n)
            if not 1 <= v <= 5:
                raise ValueError(f"{self.id}: {n} must be 1-5, got {v}")
        if not 0 <= self.control_effectiveness <= 1:
            raise ValueError(f"{self.id}: control_effectiveness must be 0-1")

    @property
    def inherent(self) -> int:
        return self.likelihood * self.impact

    def residual(self, maturity: dict[str, float] | None = None) -> float:
        """Residual = inherent x (1 - effectiveness), where effectiveness is capped by how mature
        the mapped Essential Eight controls really are (a control on paper does not reduce risk)."""
        eff = self.control_effectiveness
        if maturity is not None and self.controls:
            actual = sum(maturity.get(c, 0.0) for c in self.controls) / len(self.controls)
            eff = min(eff, actual)
        return round(self.inherent * (1 - eff), 1)


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_risks(path) -> tuple[dict, list[Risk]]:
    d = load_yaml(path)
    return d, [Risk(**r) for r in d["risks"]]


def e8_maturity(assessment: dict) -> dict[str, float]:
    out = {}
    for cid, a in assessment.items():
        if a["status"] not in STATUS_SCORE:
            raise ValueError(f"{cid}: unknown status {a['status']}")
        out[cid] = STATUS_SCORE[a["status"]]
    return out


def ml1_achieved(maturity: dict[str, float]) -> bool:
    """Maturity Level 1 is only achieved when all eight strategies are fully implemented."""
    return len(maturity) == 8 and all(v == 1.0 for v in maturity.values())


def vendor_score(q: dict) -> tuple[float, str, list[str]]:
    total = sum(x["weight"] for x in q["questions"])
    if total != 100:
        raise ValueError(f"weights must sum to 100, got {total}")
    s = sum(x["weight"] * ANSWER_SCORE[x["answer"]] for x in q["questions"])
    gaps = [x["q"] for x in q["questions"] if x["answer"] != "yes"]
    tier = "Low risk" if s >= 80 else "Moderate risk" if s >= 60 else "High risk"
    return s, tier, gaps


def coverage(controls: list[dict], framework: str) -> dict[str, list[str]]:
    """Which framework references each Essential Eight control supports."""
    m: dict[str, list[str]] = {}
    for c in controls:
        for ref in c.get(framework, []):
            m.setdefault(ref, []).append(c["id"])
    return dict(sorted(m.items()))
