# Changelog

All notable changes to **aig (Enterprise AI Governance Toolkit)** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-25

### Added
- **AI Vendor Third-Party Risk & DPA Compliance Scorer (`aig/vendor_risk.py`, #4, #7):** Scores Zero Data Retention, no-training guarantees, SOC 2 Type II, ISO 42001, residency, and subprocessor notice with SHA-256 attestation.
- **ISO/IEC 42001 AIMS Readiness Gap Analyzer (`aig/iso42001.py`, #5, #8):** Evaluates Clauses 4–10 and Annex A controls, computes maturity percentage, and prioritizes certification gaps.

## [1.0.0] - 2026-12-25

### Added
- **EU AI Act, NIST AI RMF 1.0 & ISO/IEC 42001 Governance Engine (`aig/controls.py`, #1):** Classifies AI systems into EU AI Act risk tiers (`UNACCEPTABLE` / `HIGH` / `LIMITED` / `MINIMAL`), evaluates 11 enterprise MRO controls, and signs scorecards with SHA-256 attestations.
- **MRO Model Card Validator & Renderer (`aig/model_card.py`, #2):** Validates required MRO completeness fields and renders auditable Markdown Model Cards with SHA-256 checksums.
- **Zero-Dep `aig-cli` Packaging, CI & Release Automation (`aig/cli.py`, `pyproject.toml`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`):** Added `aig-cli assess` and `aig-cli model-card`, Ruff/Bandit/pytest CI, and tag-triggered GitHub Release builds with wheel/sdist + `SHA256SUMS.txt`.
