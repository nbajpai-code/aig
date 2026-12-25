from __future__ import annotations

from aig.model_card import render_model_card_markdown, sample_model_card, validate_model_card


def test_sample_model_card_validates_and_renders_markdown():
    card = sample_model_card()
    res = validate_model_card(card)
    assert res["valid"] is True
    assert res["completeness_pct"] == 100.0
    assert len(res["card_sha256"]) == 64

    md = render_model_card_markdown(card)
    assert "# AI Model / System Card" in md
    assert "Model Card SHA-256:" in md


def test_incomplete_model_card_fails_validation():
    bad = {"model_id": "MRO-0", "evaluation_metrics": {"note": "not numeric"}}
    res = validate_model_card(bad)
    assert res["valid"] is False
    assert res["completeness_pct"] < 50.0
    assert any("numeric metric" in e for e in res["errors"])
