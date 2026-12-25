"""Third-party AI vendor DPA, data-residency, and enterprise governance risk scorer."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Dict, List


@dataclass(frozen=True)
class VendorProfile:
    """Compliance posture attributes for an external LLM / AI SaaS vendor."""

    vendor_name: str
    zero_data_retention: bool
    no_training_on_customer_data: bool
    soc2_type2: bool
    iso_42001: bool
    regional_data_residency: bool
    subprocessor_notice_days: int = 30
    uptime_sla_percent: float = 99.9


@dataclass(frozen=True)
class VendorRiskReport:
    """Weighted third-party AI risk assessment and approval recommendation."""

    vendor_name: str
    compliance_score: int
    risk_tier: str
    blockers: List[str]
    recommendation: str
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def score_ai_vendor(profile: VendorProfile) -> VendorRiskReport:
    """Score an AI vendor against enterprise DPA, privacy, and certification controls."""
    if not profile.vendor_name.strip():
        raise ValueError("vendor_name cannot be empty.")
    if profile.subprocessor_notice_days < 0:
        raise ValueError("subprocessor_notice_days must be non-negative.")

    score = 0
    blockers: List[str] = []

    if profile.no_training_on_customer_data:
        score += 25
    else:
        blockers.append("Missing contractual no-training-on-customer-data guarantee.")

    if profile.zero_data_retention:
        score += 20
    else:
        blockers.append("Zero Data Retention (ZDR) not enabled for inference payloads.")

    if profile.soc2_type2:
        score += 20
    else:
        blockers.append("Missing SOC 2 Type II independent attestation.")

    if profile.iso_42001:
        score += 15
    if profile.regional_data_residency:
        score += 10
    if profile.subprocessor_notice_days >= 30:
        score += 5
    if profile.uptime_sla_percent >= 99.9:
        score += 5

    if score >= 85 and not blockers:
        tier, rec = "LOW", "APPROVED_PRODUCTION"
    elif score >= 65 and profile.no_training_on_customer_data:
        tier, rec = "MEDIUM", "APPROVED_WITH_COMPENSATING_CONTROLS"
    else:
        tier, rec = "HIGH", "REJECTED_OR_SANDBOX_ONLY"

    sig = json.dumps({"vendor": profile.vendor_name, "score": score, "tier": tier}, sort_keys=True)
    digest = hashlib.sha256(sig.encode("utf-8")).hexdigest()

    return VendorRiskReport(
        vendor_name=profile.vendor_name,
        compliance_score=score,
        risk_tier=tier,
        blockers=blockers,
        recommendation=rec,
        digest_sha256=digest,
    )
