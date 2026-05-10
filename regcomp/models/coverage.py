"""
Risk-weighted coverage metric C_R (Equation 1 from the REGCOMP paper).

C_R = Σ(w_p · 1[covered(p)]) / Σ(w_p)
  where w_p = max_{h ∈ H(p)} S_h × P_h   (ε if H(p) is empty)

The ISO 14971 acceptability threshold θ is derived automatically from
the hazard table: all paths with S×P ≥ 6 must be covered, so θ equals
the fraction of total weight contributed by those paths.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from .hazard import HazardTable

_EPSILON = 0.01   # weight floor for paths not linked to any hazard
_HIGH_RISK = 6    # ISO 14971 3×3: score ≥ 6 is unacceptable


@dataclass
class CRResult:
    cr: float                       # risk-weighted coverage ∈ [0, 1]
    theta: float                    # acceptability threshold ∈ [0, 1]
    satisfied: bool                 # cr >= theta AND no high-risk path uncovered
    per_hazard: Dict[str, float]    # hazard_id → fraction of its paths covered
    uncovered_high_risk: List[str]  # path_ids with S×P ≥ 6 that are not covered

    def __str__(self) -> str:
        status = "PASS" if self.satisfied else "FAIL"
        return (
            f"C_R={self.cr:.3f}  θ={self.theta:.3f}  [{status}]  "
            f"uncovered high-risk paths: {len(self.uncovered_high_risk)}"
        )


def compute_cr(
    path_coverage: Dict[str, bool],
    hazard_table: HazardTable,
    epsilon: float = _EPSILON,
    high_risk_threshold: int = _HIGH_RISK,
) -> CRResult:
    """
    Compute C_R from an LCOV-derived path_coverage dict and a HazardTable.

    path_coverage maps path_id → covered (True/False).
    Paths absent from path_coverage are treated as uncovered.
    """
    if not path_coverage:
        return CRResult(
            cr=1.0, theta=0.0, satisfied=True,
            per_hazard={}, uncovered_high_risk=[],
        )

    # Build per-path weight: max(S×P) across all hazards for that path.
    weight: Dict[str, float] = {}
    for path_id in path_coverage:
        hazards = hazard_table.hazards_for_path(path_id)
        weight[path_id] = (
            float(max(h.risk_score for h in hazards)) if hazards else epsilon
        )

    denominator = sum(weight.values())
    if denominator == 0.0:
        return CRResult(
            cr=1.0, theta=0.0, satisfied=True,
            per_hazard={}, uncovered_high_risk=[],
        )

    numerator = sum(weight[p] for p, cov in path_coverage.items() if cov)
    cr = numerator / denominator

    # Threshold: derived from the weight of high-risk paths.
    # θ = (total weight of high-risk paths) / (total weight of all paths).
    # Satisfying the threshold requires covering ALL high-risk paths AND cr ≥ θ.
    high_risk_path_ids = [
        p for p, w in weight.items() if w >= high_risk_threshold
    ]
    uncovered_high_risk = [
        p for p in high_risk_path_ids if not path_coverage.get(p, False)
    ]
    theta = sum(weight[p] for p in high_risk_path_ids) / denominator

    # Per-hazard coverage fraction.
    per_hazard: Dict[str, float] = {}
    for h in hazard_table.hazards:
        assigned = hazard_table.paths_for_hazard(h.id)
        if not assigned:
            per_hazard[h.id] = 1.0
            continue
        covered = sum(1 for a in assigned if path_coverage.get(a.path_id, False))
        per_hazard[h.id] = covered / len(assigned)

    satisfied = (cr >= theta) and (not uncovered_high_risk)

    return CRResult(
        cr=cr,
        theta=theta,
        satisfied=satisfied,
        per_hazard=per_hazard,
        uncovered_high_risk=uncovered_high_risk,
    )
