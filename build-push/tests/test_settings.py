from pathlib import Path

import pytest
from pydantic import ValidationError
from slipstage.enums import Registry
from slipstage.errors import EngineUnreachableError

from models import Name
from settings import Inputs


@pytest.fixture(autouse=True)
def output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "output"
    path.touch()
    monkeypatch.setenv("SLIPSTAGE_ENGINE", "docker")
    monkeypatch.setenv("GITHUB_OUTPUT", str(path))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(path))
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/name")
    monkeypatch.setenv("GITHUB_SHA", "abc123")
    monkeypatch.setenv("GITHUB_WORKSPACE", str(tmp_path))
    return path


@pytest.mark.parametrize(
    ("text", "repository", "tag"),
    [
        ("ghcr.io/owner/name:latest", "ghcr.io/owner/name", "latest"),
        ("ghcr.io/owner/name", "ghcr.io/owner/name", None),
        ("localhost:5000/name", "localhost:5000/name", None),
        ("localhost:5000/name:1.0", "localhost:5000/name", "1.0"),
    ],
)
def test_name(text: str, repository: str, tag: str | None) -> None:
    name = Name.model_validate(text)
    assert (str(name.repository), name.tag) == (repository, tag)


@pytest.mark.parametrize("text", ["owner/name:latest", "ghcr.io/owner/name:", "ghcr.io/owner/name:a b"])
def test_invalid_name(text: str) -> None:
    with pytest.raises(ValidationError):
        Name.model_validate(text)


def test_empty_inputs_take_defaults(monkeypatch: pytest.MonkeyPatch, output: Path) -> None:
    for name in ("SLIPSTAGE_REGISTRY", "SLIPSTAGE_NO_CACHE", "PUSH", "TAGS"):
        monkeypatch.setenv(name, "")
    inputs = Inputs()
    assert (inputs.registry, inputs.push, inputs.tags, inputs.output) == (Registry.GHCR, False, [], output)


def test_links_to_a_file_in_the_repository(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "lts").mkdir()
    monkeypatch.chdir(tmp_path / "lts")
    link = Inputs().link(Path("slipstage.yaml"))
    assert link == "https://github.com/owner/name/blob/abc123/lts/slipstage.yaml"


def test_tags_split_on_commas_and_lines(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAGS", "ghcr.io/a/b:1, ghcr.io/a/b:2\n\nghcr.io/a/c\n")
    assert [each.tag for each in Inputs().tags] == ["1", "2", None]


def test_push_needs_tags(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PUSH", "true")
    with pytest.raises(ValidationError, match="push needs tags"):
        Inputs()


def test_podman_without_systemd(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SLIPSTAGE_ENGINE", "podman")
    monkeypatch.setenv("PATH", "")
    with pytest.raises(EngineUnreachableError, match="can't start podman's socket"):
        Inputs()
