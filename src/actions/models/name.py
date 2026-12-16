"""
A name to push under.
"""

from collections.abc import Iterable
from typing import Any

from pydantic import BaseModel, ConfigDict, model_validator
from slipstage.registry import Repository, Tag


class Name(BaseModel):
    """
    A name to push a slip as, such as `ghcr.io/owner/name:latest`.
    """

    model_config = ConfigDict(frozen=True)

    repository: Repository
    tag: Tag | None = None

    @model_validator(mode="before")
    @classmethod
    def _parse(cls, value: Any) -> Any:
        """
        Split `repository:tag`. Only a colon after the last slash starts a tag; another is the registry's port.
        """
        if not isinstance(value, str):
            return value
        path, slash, last = value.rpartition("/")
        name, colon, tag = last.partition(":")
        return {"repository": f"{path}{slash}{name}", "tag": tag if colon else None}


def by_repository(names: Iterable[Name]) -> dict[Repository, list[Tag]]:
    """
    The tags asked for in each repository, which are none if it was only named.
    """
    tags: dict[Repository, list[Tag]] = {}
    for name in names:
        tags.setdefault(name.repository, []).extend([name.tag] if name.tag else [])
    return tags
