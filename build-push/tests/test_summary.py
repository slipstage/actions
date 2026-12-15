from pathlib import Path

import pytest
from pydantic import ByteSize
from slipstage.manifest import Manifest
from slipstage.registry import Repository
from slipstage.stages.export import Exported
from slipstage.stages.push import Pushed

import summary

DIGEST = f"sha256:{'a' * 64}"
MANIFEST = """
name: My Desktop
version: 1.0
description: GNOME on Debian
from:
  distro: debian
  release: lts
build:
  desktop:
    plugin: apt
    packages:
      - gnome
"""
BUILT = """\
### My Desktop

| slip | version | base | arch | size | disk |
| --- | --- | --- | --- | --- | --- |
| `my-desktop_1.0.slip` | 1.0 | `debian:lts` | `amd64` | 2.0GiB | 8.0GiB |
"""
PUSHED = f"""
| pushed | digest |
| --- | --- |
| `ghcr.io/a/b:1` | `{DIGEST}` |
| `ghcr.io/a/b:2` | `{DIGEST}` |
"""


@pytest.fixture
def slip() -> Exported:
    sizes = {"size": ByteSize(2 * 1024**3), "disk_size": ByteSize(8 * 1024**3)}
    return Exported(path=Path("my-desktop_1.0.slip"), digest=DIGEST, disk_digest=DIGEST, **sizes)


def test_built(slip: Exported) -> None:
    assert summary.markdown(Manifest.from_yaml(MANIFEST), slip, []) == BUILT


def test_pushed(slip: Exported) -> None:
    pushed = [Pushed(repository=Repository.model_validate("ghcr.io/a/b"), tags=["1", "2"], digest=DIGEST)]
    assert summary.markdown(Manifest.from_yaml(MANIFEST), slip, pushed) == BUILT + PUSHED
