"""
Enterprise AI Governance Control Evaluator (EU AI Act, NIST AI RMF 1.0, ISO/IEC 42001).

Classifies AI system risk tiers under the EU AI Act, evaluates 10 core
Model Risk Office (MRO) governance controls, and emits a SHA-256 signed
compliance scorecard with zero external dependencies.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import json
from typing import Any, Dict, List

UNACCEPTABLE_DOMAINS = {
    "social_scoring",
    "subliminal_manipulation",
    "untargeted_biometric_scraping",
    "emotion_recognition_workplace",
}

HIGH_RISK_DOMAINS = {
    "critical_infrastructure",
    "medical_device",
    "credit_scoring",
    "employment_screening",
    "law_enforcement",
    "cybersecurity_autonomous_containment",
    "biometric_identification",
}

LIMITED_RISK_DOMAINS = {
    "customer_chatbot",
    "content_generation",
    "synthetic_media",
    "developer_copilot",
}


@dataclass(frozen=True)
class AiSystemProfile:
    system_id: str
    name: str
    domain: str
    owner: str
    uses_personal_data: bool = False
    autonomous_actions: bool = False
    has_fria: bool = False
    has_hitl_oversight: bool = False
    has_model_card: bool = False
    has_red_team_eval: bool = False
    has_audit_logging: bool = False
    has_prompt_injection_guard: bool = False
    has_bias_testing: bool = False
    has_rollback_plan: bool = False
    has_transparency_label: bool = False
    has_data_lineage: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


def classify_eu_ai_act_risk(profile: AiSystemProfile) -> Dict[str, Any]:
    """Classify an AI system into EU AI Act risk tiers and list statutory obligations."""
    domain = profile.domain.strip().lower()
    if domain in UNACCEPTABLE_DOMAINS:
        return {
            "risk_tier": "UNACCEPTABLE",
            "permitted": False,
            "obligations": [
                "Prohibited under EU AI Act Art. 5 — deployment must be blocked.",
            ],
        }
    if domain in HIGH_RISK_DOMAINS or (profile.autonomous_actions and profile.uses_personal_data):
        return {
            "risk_tier": "HIGH",
            "permitted": True,
            "obligations": [
                "Fundamental Rights Impact Assessment (FRIA)",
                "Human-in-the-Loop (HITL) oversight & kill-switch",
                "Tamper-evident audit logging & data lineage",
                "Adversarial robustness / red-team evaluation",
                "Bias & fairness testing before release",
            ],
        }
    if domain in LIMITED_RISK_DOMAINS or profile.autonomous_actions:
        return {
            "risk_tier": "LIMITED",
            "permitted": True,
            "obligations": [
                "Explicit AI transparency disclosure / labeling",
                "Basic audit logging & prompt-injection defenses",
            ],
        }
    return {
        "risk_tier": "MINIMAL",
        "permitted": True,
        "obligations": ["Voluntary NIST AI RMF best practices"],
    }


def evaluate_governance_controls(profile: AiSystemProfile) -> Dict[str, Any]:
    """Evaluate enterprise AI governance controls across EU AI Act, NIST AI RMF, and ISO 42001."""
    eu = classify_eu_ai_act_risk(profile)
    tier = eu["risk_tier"]
    is_high = tier == "HIGH"

    control_specs = [
        ("GOV-01", "NIST GOVERN / ISO 42001", "Named accountable system owner", bool(profile.owner.strip()), True),
        ("MAP-01", "EU AI Act Art. 27 / NIST MAP", "Fundamental Rights Impact Assessment (FRIA)", profile.has_fria, is_high),
        ("MAP-02", "ISO 42001 / NIST MAP", "Model / System Card documented", profile.has_model_card, True),
        ("MAP-03", "EU AI Act Art. 10 / ISO 42001", "Training & retrieval data lineage tracked", profile.has_data_lineage, is_high or profile.uses_personal_data),
        ("MEA-01", "NIST MEASURE / OWASP ASI01", "Adversarial red-team evaluation executed", profile.has_red_team_eval, is_high or profile.autonomous_actions),
        ("MEA-02", "EU AI Act Art. 10 / NIST MEASURE", "Bias & fairness evaluation completed", profile.has_bias_testing, is_high or profile.uses_personal_data),
        ("MAN-01", "EU AI Act Art. 14 / NIST MANAGE", "Human-in-the-Loop (HITL) oversight gate", profile.has_hitl_oversight, is_high or profile.autonomous_actions),
        ("MAN-02", "EU AI Act Art. 12 / ISO 42001", "Tamper-evident audit logging enabled", profile.has_audit_logging, True),
        ("MAN-03", "OWASP ASI01 / NIST MANAGE", "Prompt-injection / runtime guardrail active", profile.has_prompt_injection_guard, profile.autonomous_actions or tier in ("HIGH", "LIMITED")),
        ("MAN-04", "ISO 42001 / MRO", "Tested incident rollback & kill-switch plan", profile.has_rollback_plan, is_high or profile.autonomous_actions),
        ("TRN-01", "EU AI Act Art. 50", "AI interaction / synthetic output transparency label", profile.has_transparency_label, tier in ("HIGH", "LIMITED")),
    ]

    results: List[Dict[str, Any]] = []
    applicable_total = 0
    applicable_passed = 0
    blocking_gaps: List[str] = []

    for cid, framework, desc, satisfied, required in control_specs:
        if not required:
            status = "NOT_APPLICABLE"
        elif satisfied:
            status = "PASS"
            applicable_total += 1
            applicable_passed += 1
        else:
            status = "FAIL"
            applicable_total += 1
            blocking_gaps.append(f"[{cid}] {desc} ({framework})")

        results.append(
            {
                "control_id": cid,
                "framework": framework,
                "description": desc,
                "required": required,
                "status": status,
            }
        )

    score_pct = round((applicable_passed / applicable_total) * 100.0, 2) if applicable_total else 100.0
    if not eu["permitted"]:
        decision = "PROHIBITED"
    elif not blocking_gaps:
        decision = "APPROVED"
    else:
        decision = "BLOCKED"

    report: Dict[str, Any] = {
        "system": asdict(profile),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "eu_ai_act": eu,
        "decision": decision,
        "compliance_score_pct": score_pct,
        "controls_applicable": applicable_total,
        "controls_passed": applicable_passed,
        "blocking_gaps": blocking_gaps,
        "controls": results,
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")
    report["attestation_sha256"] = hashlib.sha256(canonical).hexdigest()
    return report


def sample_compliant_high_risk_system() -> AiSystemProfile:
    return AiSystemProfile(
        system_id="AI-SOC-001",
        name="Enterprise Agentic SOC Triage Pipeline",
        domain="cybersecurity_autonomous_containment",
        owner="security-platform-mro@example.com",
        uses_personal_data=True,
        autonomous_actions=True,
        has_fria=True,
        has_hitl_oversight=True,
        has_model_card=True,
        has_red_team_eval=True,
        has_audit_logging=True,
        has_prompt_injection_guard=True,
        has_bias_testing=True,
        has_rollback_plan=True,
        has_transparency_label=True,
        has_data_lineage=True,
    )
