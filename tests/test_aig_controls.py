from __future__ import annotations

from aig.controls import (
    AiSystemProfile,
    classify_eu_ai_act_risk,
    evaluate_governance_controls,
    sample_compliant_high_risk_system,
)


def test_eu_ai_act_prohibited_high_and_minimal_tiers():
    banned = AiSystemProfile("AI-BAN", "Social Scorer", "social_scoring", "owner@example.com")
    eu_ban = classify_eu_ai_act_risk(banned)
    assert eu_ban["risk_tier"] == "UNACCEPTABLE"
    assert eu_ban["permitted"] is False
    assert evaluate_governance_controls(banned)["decision"] == "PROHIBITED"

    minimal = AiSystemProfile(
        "AI-MIN", "Spam Filter", "spam_filter", "owner@example.com",
        has_model_card=True, has_audit_logging=True,
    )
    assert classify_eu_ai_act_risk(minimal)["risk_tier"] == "MINIMAL"
    assert evaluate_governance_controls(minimal)["decision"] == "APPROVED"


def test_high_risk_governance_controls_pass_and_block_missing_gates():
    good = sample_compliant_high_risk_system()
    rep = evaluate_governance_controls(good)
    assert rep["eu_ai_act"]["risk_tier"] == "HIGH"
    assert rep["decision"] == "APPROVED"
    assert rep["compliance_score_pct"] == 100.0
    assert len(rep["attestation_sha256"]) == 64

    missing = AiSystemProfile(
        system_id="AI-BAD",
        name="Unverified Credit Scorer",
        domain="credit_scoring",
        owner="team@example.com",
        has_model_card=True,
    )
    bad_rep = evaluate_governance_controls(missing)
    assert bad_rep["decision"] == "BLOCKED"
    assert bad_rep["compliance_score_pct"] < 50.0
    assert len(bad_rep["blocking_gaps"]) >= 5
