import json
from pathlib import Path

import pytest
from pydantic import ByteSize, ValidationError
from slipstage.registry import Repository
from slipstage.stages.export import Slip
from slipstage.stages.push import Pushed

from actions.models import Name, Outputs, by_repository

DIGEST = f"sha256:{'a' * 64}"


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


def test_tags_by_repository() -> None:
    names = map(Name.model_validate, ["ghcr.io/a/b:1", "ghcr.io/a/c", "ghcr.io/a/b", "ghcr.io/a/b:2"])
    assert {str(each): tags for each, tags in by_repository(names).items()} == {
        "ghcr.io/a/b": ["1", "2"],
        "ghcr.io/a/c": [],
    }


@pytest.fixture
def slip(tmp_path: Path) -> Slip:
    path = tmp_path / "a.slip"
    path.touch()
    return Slip(path=path, digest=DIGEST, size=ByteSize(0))


def test_outputs_without_a_push(slip: Slip) -> None:
    assert Outputs.of([], slip).model_dump(mode="json", exclude_none=True) == {"slip": str(slip.path)}


def test_outputs_of_a_push() -> None:
    repository = Repository.model_validate("ghcr.io/a/b")
    pushed = [Pushed(repository=repository, tags=[tag], digest=DIGEST) for tag in ("1", "2")]
    result = Outputs.of(pushed).model_dump(mode="json", exclude_none=True)
    assert result.keys() == {"digest", "metadata"}
    assert result["digest"] == DIGEST
    assert json.loads(result["metadata"]) == {
        "containerimage.digest": DIGEST,
        "image.name": "ghcr.io/a/b:1,ghcr.io/a/b:2",
    }
