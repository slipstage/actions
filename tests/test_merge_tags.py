from pathlib import Path

import pytest
from slipstage.errors import PushError
from slipstage.stages import push
from slipstage.stages.push import Pushed, Target

from actions.cli import merge_tags_action

DIGEST = f"sha256:{'a' * 64}"


@pytest.fixture
def merged(monkeypatch: pytest.MonkeyPatch) -> list[Target]:
    """What reaches slipstage instead of a registry."""
    targets: list[Target] = []

    async def merge(target: Target) -> Pushed:
        targets.append(target)
        return Pushed(repository=target.repository, tags=target.tags, digest=DIGEST)

    monkeypatch.setattr(push, "merge", merge)
    return targets


def test_merges_and_reports(
    merged: list[Target], monkeypatch: pytest.MonkeyPatch, workflow_files: tuple[Path, Path]
) -> None:
    monkeypatch.setenv("TAGS", "ghcr.io/a/b:lts, ghcr.io/a/b")
    monkeypatch.setenv("SOURCES", f"lts-amd64\n{DIGEST}\n")
    merge_tags_action()
    [target] = merged
    assert (str(target.repository), target.tags) == ("ghcr.io/a/b", ["lts"])
    assert target.sources == ["lts-amd64", DIGEST]
    output, summary = workflow_files
    assert f"digest={DIGEST}\n" in output.read_text()
    assert "- **merged**: `lts-amd64`" in summary.read_text()


@pytest.mark.parametrize(
    ("inputs", "message"),
    [
        ({"TAGS": "", "SOURCES": "lts-amd64"}, "TAGS: "),
        ({"TAGS": "ghcr.io/a/b:lts", "SOURCES": ""}, "SOURCES: "),
        ({"TAGS": "ghcr.io/a/b:lts", "SOURCES": "../c"}, "SOURCES.0: "),
        ({"TAGS": "ghcr.io/a/b:lts ghcr.io/a/c:lts", "SOURCES": "lts-amd64"}, "one repository"),
    ],
)
def test_bad_inputs_are_annotated(
    merged: list[Target],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    inputs: dict[str, str],
    message: str,
) -> None:
    for name, value in inputs.items():
        monkeypatch.setenv(name, value)
    with pytest.raises(SystemExit, match="1"):
        merge_tags_action()
    err = capsys.readouterr().err
    assert "::error::" in err
    assert message in err
    assert not merged


def test_a_refused_merge_fails_the_step(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], workflow_files: tuple[Path, Path]
) -> None:
    async def refuse(_: Target) -> Pushed:
        msg = "more than one is for the same architecture"
        raise PushError(msg)

    monkeypatch.setattr(push, "merge", refuse)
    monkeypatch.setenv("TAGS", "ghcr.io/a/b:lts")
    monkeypatch.setenv("SOURCES", "one two")
    with pytest.raises(SystemExit, match="1"):
        merge_tags_action()
    err = capsys.readouterr().err
    assert "::error::more than one is for the same architecture" in err
    assert not workflow_files[0].read_text()
