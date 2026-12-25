"""Unit tests for aig.vendor_risk."""

import pytest

from aig.vendor_risk import VendorProfile, score_ai_vendor


def test_score_ai_vendor_approved_vs_rejected() -> None:
    strong = VendorProfile("EnterpriseAI", True, True, True, True, True, 30, 99.95)
    rep = score_ai_vendor(strong)
    assert rep.compliance_score == 100
    assert rep.risk_tier == "LOW"
    assert rep.recommendation == "APPROVED_PRODUCTION"
    assert len(rep.digest_sha256) == 64

    weak = VendorProfile("ShadowLLM", False, False, False, False, False, 0, 95.0)
    rep_weak = score_ai_vendor(weak)
    assert rep_weak.risk_tier == "HIGH"
    assert rep_weak.recommendation == "REJECTED_OR_SANDBOX_ONLY"
    assert len(rep_weak.blockers) == 3


def test_score_ai_vendor_validation() -> None:
    with pytest.raises(ValueError):
        score_ai_vendor(VendorProfile("", True, True, True, True, True))
