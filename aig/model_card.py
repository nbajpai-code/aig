"""
Enterprise Model Card & System Card Validator / Generator (aig v1.0.0).

Validates MRO-required model card artifacts (intended use, out-of-scope uses,
evaluation metrics, bias/red-team attestations, HITL owner, rollback plan) and
renders standardized Markdown Model Cards with SHA-256 checksums.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List

REQUIRED_MODEL_CARD_FIELDS = (
    "model_id",
    "model_name",
    "version",
    "owner",
    "intended_use",
    "out_of_scope_uses",
    "training_data_summary",
    "evaluation_metrics",
    "safety_and_red_team",
    "hitl_and_rollback",
)


def validate_model_card(card: Dict[str, Any]) -> Dict[str, Any]:
    """Validate a Model/System Card dict against enterprise MRO completeness gates."""
    errors: List[str] = []
    if not isinstance(card, dict):
        return {"valid": False, "errors": ["Model card payload must be a JSON object."], "completeness_pct": 0.0}

    present = 0
    for field_name in REQUIRED_MODEL_CARD_FIELDS:
        val = card.get(field_name)
        if val is None or (isinstance(val, (str, list, dict)) and not val):
            errors.append(f"Missing or empty required MRO field: '{field_name}'.")
        else:
            present += 1

    metrics = card.get("evaluation_metrics")
    if isinstance(metrics, dict) and not any(isinstance(v, (int, float)) for v in metrics.values()):
        errors.append("Field 'evaluation_metrics' must include at least one numeric metric.")

    completeness = round((present / len(REQUIRED_MODEL_CARD_FIELDS)) * 100.0, 2)
    canonical = json.dumps(card, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "valid": len(errors) == 0,
        "completeness_pct": completeness,
        "errors": errors,
        "card_sha256": hashlib.sha256(canonical).hexdigest(),
    }


def render_model_card_markdown(card: Dict[str, Any]) -> str:
    """Render a validated Model Card dictionary into auditable Markdown."""
    validation = validate_model_card(card)
    metrics = card.get("evaluation_metrics") or {}
    metric_lines = [f"- **{k}:** `{v}`" for k, v in sorted(metrics.items())] or ["_None provided._"]
    out_of_scope = card.get("out_of_scope_uses") or []
    oos_lines = [f"- {item}" for item in out_of_scope] if isinstance(out_of_scope, list) else [f"- {out_of_scope}"]

    lines = [
        f"# AI Model / System Card — `{card.get('model_id', 'UNKNOWN')}`",
        "",
        f"**Name:** {card.get('model_name', 'Untitled')} | **Version:** `{card.get('version', '0.0.0')}` | "
        f"**Owner:** `{card.get('owner', 'unassigned')}`",
        f"**MRO Completeness:** `{validation['completeness_pct']}%` | **Valid:** `{validation['valid']}`",
        "",
        "## Intended Use",
        str(card.get("intended_use", "_Not documented._")),
        "",
        "## Out-of-Scope & Prohibited Uses",
        *oos_lines,
        "",
        "## Training & Retrieval Data Lineage",
        str(card.get("training_data_summary", "_Not documented._")),
        "",
        "## Evaluation Metrics",
        *metric_lines,
        "",
        "## Safety, Bias & Red-Team Attestation",
        str(card.get("safety_and_red_team", "_Not documented._")),
        "",
        "## Human-in-the-Loop (HITL) & Rollback Plan",
        str(card.get("hitl_and_rollback", "_Not documented._")),
        "",
        f"`Model Card SHA-256: {validation['card_sha256']}`",
    ]
    return "\n".join(lines) + "\n"


def sample_model_card() -> Dict[str, Any]:
    return {
        "model_id": "MRO-SOC-2026-01",
        "model_name": "Agentic SOC Triage & Investigation Pipeline",
        "version": "3.3.1",
        "owner": "security-ai-mro@example.com",
        "intended_use": "Assist Tier-1/Tier-2 SOC analysts with OCSF alert correlation, MITRE mapping, and HITL-gated containment proposals.",
        "out_of_scope_uses": [
            "Unattended production firewall/IAM mutations without human sign-off",
            "Employee performance scoring or HR decisions",
        ],
        "training_data_summary": "Zero proprietary PII fine-tuning; deterministic policy rules + grounded SIEM telemetry.",
        "evaluation_metrics": {"f1_score": 1.0, "owasp_asi01_resistance": 1.0, "false_positive_rate": 0.0},
        "safety_and_red_team": "Passed 100-alert adversarial OWASP ASI01 benchmark and isolated purple-team readiness suite (Grade A+).",
        "hitl_and_rollback": "Mandatory HITL gate for all write tools; declarative playbook rollback instructions recorded in SHA-256 evidence store.",
    }
