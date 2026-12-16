from pathlib import Path

import pytest

from actions.models import Outputs
from actions.workflow import Workflow


def test_links_to_a_file_in_the_repository(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "lts").mkdir()
    monkeypatch.chdir(tmp_path / "lts")
    link = Workflow().link(Path("slipstage.yaml"))
    assert link == "https://github.com/owner/name/blob/abc123/lts/slipstage.yaml"


def test_keeps_what_earlier_steps_wrote(workflow_files: tuple[Path, Path]) -> None:
    output, summary = workflow_files
    output.write_text("a=1\n")
    summary.write_text("before\n")
    digest = f"sha256:{'a' * 64}"
    Workflow().finish(Outputs(digest=digest), "after\n")
    assert output.read_text() == f"a=1\ndigest={digest}\n"
    assert summary.read_text() == "before\nafter\n"
