import json
from pathlib import Path

import pytest
from pydantic import ByteSize
from slipstage.registry import Repository
from slipstage.stages.export import Slip
from slipstage.stages.push import Pushed

from models import Outputs

DIGEST = f"sha256:{'a' * 64}"


@pytest.fixture
def slip(tmp_path: Path) -> Slip:
    path = tmp_path / "a.slip"
    path.touch()
    return Slip(path=path, digest=DIGEST, size=ByteSize(0))


def written(outputs: Outputs, path: Path) -> dict[str, str]:
    outputs.write(path)
    return dict(line.split("=", 1) for line in path.read_text().splitlines())


def test_built(slip: Slip, tmp_path: Path) -> None:
    assert written(Outputs.of(slip, []), tmp_path / "output") == {"slip": str(slip.path)}


def test_pushed(slip: Slip, tmp_path: Path) -> None:
    repository = Repository.model_validate("ghcr.io/a/b")
    pushed = [Pushed(repository=repository, tags=[tag], digest=DIGEST) for tag in ("1", "2")]
    result = written(Outputs.of(slip, pushed), tmp_path / "output")
    assert result["digest"] == DIGEST
    assert json.loads(result["metadata"]) == {
        "containerimage.digest": DIGEST,
        "image.name": "ghcr.io/a/b:1,ghcr.io/a/b:2",
    }
