"""
The workflow run that an action is part of.
"""

from pathlib import Path
from urllib.parse import quote

from pydantic import DirectoryPath, FilePath, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from actions.models import Outputs


class Workflow(BaseSettings):
    """
    What GitHub says about the run, from `GITHUB_*`, and the files it reads results from.
    """

    model_config = SettingsConfigDict(env_prefix="GITHUB_", frozen=True)

    output: FilePath
    step_summary: FilePath
    server_url: HttpUrl
    repository: str
    sha: str
    workspace: DirectoryPath

    def link(self, path: Path) -> str:
        """
        The address of a file in the repository, at the commit that was built.
        """
        file = path.resolve().relative_to(self.workspace.resolve(), walk_up=True)
        return f"{self.server_url}{self.repository}/blob/{self.sha}/{quote(file.as_posix())}"

    def finish(self, outputs: Outputs, summary: str) -> None:
        """
        Set the action's outputs and add to the summary on the run's page.
        """
        values = outputs.model_dump(mode="json", exclude_none=True)
        _add(self.output, "".join(f"{name}={value}\n" for name, value in values.items()))
        _add(self.step_summary, summary)


def _add(path: Path, text: str) -> None:
    """
    Add to a file that earlier steps may have written to.
    """
    with path.open("a", encoding="utf-8") as file:
        file.write(text)
