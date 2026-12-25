"""Unit tests for aig.iso42001."""

import pytest

from aig.iso42001 import ISO42001_CLAUSES, assess_iso42001_readiness


def test_iso42001_ready_and_gaps() -> None:
    full = {c: 3 for c in ISO42001_CLAUSES}
    rep = assess_iso42001_readiness("Acme Corp", full)
    assert rep.certification_ready is True
    assert rep.maturity_percent == 75.0
    assert rep.priority_gaps == []

    partial = {"C4_Context": 4, "C5_Leadership": 1}
    rep2 = assess_iso42001_readiness("StartupAI", partial)
    assert rep2.certification_ready is False
    assert len(rep2.priority_gaps) >= 8


def test_iso42001_validation() -> None:
    with pytest.raises(ValueError):
        assess_iso42001_readiness("", {})
    with pytest.raises(ValueError):
        assess_iso42001_readiness("Org", {"C4_Context": 5})
