from pathlib import Path

import pytest
from pydantic import ByteSize
from slipstage.manifest import Manifest
from slipstage.registry import Repository
from slipstage.stages.export import Exported
from slipstage.stages.push import Pushed

from actions import summary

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
SOURCE = "https://github.com/a/b/blob/main/slipstage.yaml"
ABOUT = f"""\
## My Desktop 1.0

GNOME on Debian

- **source**: [slipstage.yaml]({SOURCE})
- **base**: `debian:lts` for `amd64`
- **size**: 2.0GiB, or 8.0GiB uncompressed
"""


@pytest.fixture
def slip() -> Exported:
    sizes = {"size": ByteSize(2 * 1024**3), "disk_size": ByteSize(8 * 1024**3)}
    return Exported(path=Path("my-desktop_1.0.slip"), digest=DIGEST, disk_digest=DIGEST, **sizes)


def test_not_pushed(slip: Exported) -> None:
    assert summary.built(Manifest.from_yaml(MANIFEST), SOURCE, slip, []) == ABOUT + "- **pushed**: -\n"


def test_pushed(slip: Exported) -> None:
    pushed = [Pushed(repository=Repository.model_validate("ghcr.io/a/b"), tags=["1", "2"], digest=DIGEST)]
    names = f"- **pushed**: `ghcr.io/a/b:1@{DIGEST}`, `ghcr.io/a/b:2@{DIGEST}`\n"
    assert summary.built(Manifest.from_yaml(MANIFEST), SOURCE, slip, pushed) == ABOUT + names


def test_merged() -> None:
    pushed = Pushed(repository=Repository.model_validate("ghcr.io/a/b"), tags=["1", "2"], digest=DIGEST)
    assert (
        summary.merged(["1-amd64", "1-arm64"], pushed)
        == f"""\
## ghcr.io/a/b

- **merged**: `1-amd64`, `1-arm64`
- **pushed**: `ghcr.io/a/b:1@{DIGEST}`, `ghcr.io/a/b:2@{DIGEST}`
"""
    )
