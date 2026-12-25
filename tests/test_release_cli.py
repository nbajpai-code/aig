from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

from aig import __version__

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_aig_release_metadata_and_cli():
    pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, flags=re.MULTILINE)
    assert m is not None and m.group(1) == __version__
    assert f"## [{__version__}]" in (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    ver = subprocess.run(
        [sys.executable, "-m", "aig.cli", "--version"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert __version__ in ver.stdout

    assess = subprocess.run(
        [sys.executable, "-m", "aig.cli", "assess"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(assess.stdout)["decision"] == "APPROVED"

    card = subprocess.run(
        [sys.executable, "-m", "aig.cli", "model-card", "--format", "markdown"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert "# AI Model / System Card" in card.stdout
