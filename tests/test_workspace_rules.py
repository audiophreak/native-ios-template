"""The native layer carries the project workspace rules and shares the project's repository and workspace.

The section in `ios/AGENTS.md` is self-contained (a web release without the rules may be paired with this one), holds
in both layouts and names no generator CLI or personal directory. The layer never renders a Git repository, a
workspace directory or anything outside `ios/` and its answers file. The end-to-end scenario's log location is
configurable through PROJECT_ARTIFACTS_DIR and validated before anything runs.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SECTION = "## Project workspace and artifacts"
PERSONAL = re.compile(r"~/|/Users/|/home/|\bDeveloper/", re.IGNORECASE)


def _section(agents: str) -> str:
    start = agents.index(SECTION)
    return agents[start : agents.index("\n## ", start + len(SECTION))]


def test_ios_agents_md_carries_the_self_contained_workspace_rules(rendered: Path) -> None:
    agents = (rendered / "ios/AGENTS.md").read_text()
    assert agents.count(SECTION) == 1 and agents.index("## Commands") < agents.index(SECTION) < agents.index("## Rules")
    section = " ".join(_section(agents).split())
    for phrase in ("shares that project's workspace", "never gets its own Git repository", "`repo/`", "`private/`",
                   "`state/`", "`artifacts/`", "`cache/`", "ios/.derived-data/", "Keychain", "PROJECT_ARTIFACTS_DIR",
                   "true exit status", "no unattended deletion"):  # fmt: skip
        assert phrase in section, phrase
    assert "devkit" not in section.lower() and not PERSONAL.search(section)
    assert "../AGENTS.md" not in section  # does not rely on the web layer having the rules


def test_the_readme_explains_build_output_and_logs(rendered: Path) -> None:
    readme = (rendered / "ios/README.md").read_text()
    assert "## Build output and logs" in readme and "PROJECT_ARTIFACTS_DIR=../artifacts" in readme
    assert not PERSONAL.search(readme)


def test_the_layer_renders_no_repository_and_no_workspace_directory(rendered: Path) -> None:
    top = sorted(p.name for p in rendered.iterdir())
    assert top == [".copier-answers.ios.yml", "ios"], top
    for name in (".git", "repo", "private", "state", "artifacts", "cache"):
        assert not (rendered / "ios" / name).exists(), name
    assert ".derived-data/" in (rendered / "ios/.gitignore").read_text().splitlines()


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_e2e_refuses_a_log_location_that_is_not_an_existing_directory_before_doing_anything(rendered: Path, tmp_path: Path) -> None:
    missing = tmp_path / "no-such-artifacts"
    result = subprocess.run(
        ["node", str(rendered / "ios/scripts/e2e.mjs")],
        cwd=tmp_path, env={**os.environ, "PROJECT_ARTIFACTS_DIR": str(missing)},
        capture_output=True, text=True, timeout=60,
    )  # fmt: skip
    assert result.returncode == 2, result.stdout + result.stderr
    assert "PROJECT_ARTIFACTS_DIR is not an existing directory" in result.stderr
    assert not missing.exists() and "[e2e] npm run" not in result.stdout  # nothing was created and no step ran


def test_e2e_writes_its_logs_into_a_timestamped_directory_inside_the_chosen_location() -> None:
    source = (Path(__file__).resolve().parents[1] / "template/ios/scripts/e2e.mjs").read_text()
    assert 'process.env.PROJECT_ARTIFACTS_DIR' in source and "`ios-e2e-${stamp}-`" in source
    assert 'say(`logs: ${logDirectory}`)' in source


def test_layer_rules_supplement_global_instructions_and_never_relax_them(rendered: Path) -> None:
    agents = (rendered / "ios/AGENTS.md").read_text()
    rules = agents[agents.index("## Rules") :]
    assert "supplement any global agent instructions" in rules and "follow the stricter one" in rules


def test_the_log_destination_claim_is_accurate(rendered: Path) -> None:
    """The script validates only that the destination exists; authorization and containment are not claimed as enforced."""
    section = " ".join(_section((rendered / "ios/AGENTS.md").read_text()).split())
    assert "checks only that the configured location is an existing directory" in section
    assert "does not restrict where that directory is" in section and "not something the script enforces" in section
    readme = " ".join((rendered / "ios/README.md").read_text().split())
    assert "only checks that the directory exists" in readme
