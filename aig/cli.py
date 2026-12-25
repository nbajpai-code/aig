"""Unified CLI entrypoint for aig (Enterprise AI Governance Toolkit)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from aig import __version__
from aig.controls import (
    AiSystemProfile,
    evaluate_governance_controls,
    sample_compliant_high_risk_system,
)
from aig.model_card import (
    render_model_card_markdown,
    sample_model_card,
    validate_model_card,
)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aig-cli",
        description="Enterprise AI Governance CLI (EU AI Act, NIST AI RMF, ISO 42001, Model Cards)",
    )
    parser.add_argument("--version", action="version", version=f"aig-cli {__version__}")
    sub = parser.add_subparsers(dest="command")

    p_assess = sub.add_parser("assess", help="Evaluate an AI system profile JSON (or built-in sample)")
    p_assess.add_argument("--profile", type=Path, default=None)

    p_card = sub.add_parser("model-card", help="Validate or render an MRO Model Card JSON (or built-in sample)")
    p_card.add_argument("--file", type=Path, default=None)
    p_card.add_argument("--format", choices=["json", "markdown"], default="json")

    args = parser.parse_args(argv)

    if args.command == "assess":
        if args.profile is not None:
            data = json.loads(args.profile.read_text(encoding="utf-8"))
            profile = AiSystemProfile(**data)
        else:
            profile = sample_compliant_high_risk_system()
        report = evaluate_governance_controls(profile)
        print(json.dumps(report, indent=2))
        return 0 if report["decision"] == "APPROVED" else 1

    if args.command == "model-card":
        card = json.loads(args.file.read_text(encoding="utf-8")) if args.file else sample_model_card()
        if args.format == "markdown":
            print(render_model_card_markdown(card), end="")
            return 0 if validate_model_card(card)["valid"] else 1
        res = validate_model_card(card)
        print(json.dumps(res, indent=2))
        return 0 if res["valid"] else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
