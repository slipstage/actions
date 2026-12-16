import pytest
from pydantic import ValidationError
from slipstage.enums import Arch, Registry
from slipstage.errors import EngineUnreachableError

from actions.inputs.build_push import Inputs


def test_empty_inputs_take_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("SLIPSTAGE_REGISTRY", "SLIPSTAGE_ARCH", "SLIPSTAGE_NO_CACHE", "PUSH", "TAGS"):
        monkeypatch.setenv(name, "")
    inputs = Inputs()
    assert (inputs.registry, inputs.arch, inputs.push, inputs.tags) == (Registry.GHCR, None, False, [])


def test_takes_an_architecture(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SLIPSTAGE_ARCH", "arm64")
    assert Inputs().arch is Arch.ARM64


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
