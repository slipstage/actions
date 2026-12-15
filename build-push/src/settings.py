"""
The action's inputs.
"""

import subprocess
from pathlib import Path
from typing import Any, Self, override
from urllib.parse import quote

from pydantic import DirectoryPath, Field, FilePath, HttpUrl, field_validator, model_validator
from pydantic_settings import SettingsConfigDict
from slipstage.enums import Engine
from slipstage.errors import EngineUnreachableError
from slipstage.settings import Settings

from models import Name


class Inputs(Settings):
    """
    slipstage's settings, from `SLIPSTAGE_*`, with the action's own. An empty one takes its default.
    """

    model_config = SettingsConfigDict(env_ignore_empty=True, enable_decoding=False)

    push: bool = Field(default=False, validation_alias="PUSH")
    tags: list[Name] = Field(default=[], validation_alias="TAGS")
    output: FilePath = Field(validation_alias="GITHUB_OUTPUT")
    summary: FilePath = Field(validation_alias="GITHUB_STEP_SUMMARY")
    server: HttpUrl = Field(validation_alias="GITHUB_SERVER_URL")
    repository: str = Field(validation_alias="GITHUB_REPOSITORY")
    commit: str = Field(validation_alias="GITHUB_SHA")
    workspace: DirectoryPath = Field(validation_alias="GITHUB_WORKSPACE")

    @field_validator("tags", mode="before")
    @classmethod
    def _split(cls, value: Any) -> Any:
        """
        Split a list separated by commas or new lines.
        """
        return value.replace(",", "\n").split() if isinstance(value, str) else value

    @model_validator(mode="after")
    def _named(self) -> Self:
        """
        Reject a push without tags.
        """
        if self.push and not self.tags:
            msg = "push needs tags, such as ghcr.io/owner/name:latest"
            raise ValueError(msg)
        return self

    def link(self, path: Path) -> str:
        """
        The address of a file in the repository, at the commit that was built.
        """
        file = path.resolve().relative_to(self.workspace.resolve(), walk_up=True)
        return f"{self.server}{self.repository}/blob/{self.commit}/{quote(file.as_posix())}"

    @override
    def model_post_init(self, context: Any, /) -> None:
        """
        Start podman's socket, which isn't running by default as docker's is.
        """
        if self.engine is not Engine.PODMAN or self.engine_url:
            return
        try:
            subprocess.run(["systemctl", "--user", "start", "podman.socket"], check=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            msg = f"can't start podman's socket: {exc}"
            raise EngineUnreachableError(msg) from exc
