"""ISO/IEC 42001 AI Management System (AIMS) Clauses 4-10 & Annex A readiness gap analyzer."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, List, Mapping

ISO42001_CLAUSES: Dict[str, str] = {
    "C4_Context": "Context of the organization & AI stakeholder scope",
    "C5_Leadership": "AI policy, governance roles, and executive accountability",
    "C6_Planning": "AI risk assessment, impact assessment, and treatment objectives",
    "C7_Support": "Competence, resources, awareness, and documented information",
    "C8_Operation": "AI system lifecycle operational planning and impact execution",
    "C9_Evaluation": "Monitoring, measurement, internal audit, and management review",
    "C10_Improvement": "Nonconformity remediation and continual improvement",
    "AnnexA_Data": "Data quality, provenance, and lineage controls",
    "AnnexA_Verification": "AI system verification, validation, and human oversight",
}


@dataclass(frozen=True)
class Iso42001Report:
    """ISO/IEC 42001 maturity score and prioritized certification gaps."""

    organization: str
    maturity_percent: float
    certification_ready: bool
    clause_levels: Dict[str, int]
    priority_gaps: List[str]

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def assess_iso42001_readiness(
    organization: str,
    maturity_scores: Mapping[str, int],
) -> Iso42001Report:
    """Assess ISO/IEC 42001 readiness from per-clause maturity levels (0=None .. 4=Optimized)."""
    if not organization.strip():
        raise ValueError("organization cannot be empty.")

    levels: Dict[str, int] = {}
    gaps: List[str] = []
    total = 0

    for clause in ISO42001_CLAUSES:
        lvl = int(maturity_scores.get(clause, 0))
        if lvl < 0 or lvl > 4:
            raise ValueError(f"Clause '{clause}' maturity level {lvl} must be in 0..4.")
        levels[clause] = lvl
        total += lvl
        if lvl < 3:
            gaps.append(f"{clause}: {ISO42001_CLAUSES[clause]} (level {lvl}/4)")

    max_points = len(ISO42001_CLAUSES) * 4
    pct = round(100.0 * total / max_points, 2)
    ready = pct >= 75.0 and all(v >= 2 for v in levels.values())

    return Iso42001Report(
        organization=organization.strip(),
        maturity_percent=pct,
        certification_ready=ready,
        clause_levels=levels,
        priority_gaps=gaps,
    )
