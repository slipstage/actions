"""
The action's outputs.
"""

from pathlib import Path
from typing import Self

from pydantic import BaseModel, FilePath, field_serializer
from slipstage.registry import Digest
from slipstage.stages.export import Slip
from slipstage.stages.push import Pushed

from models.metadata import Metadata


class Outputs(BaseModel):
    """
    The outputs. Without a push there is only the slip.
    """

    slip: FilePath
    digest: Digest | None = None
    metadata: Metadata | None = None

    @classmethod
    def of(cls, slip: Slip, pushed: list[Pushed]) -> Self:
        """
        The outputs for a slip and where it was pushed.
        """
        path = slip.path.resolve()
        if not pushed:
            return cls(slip=path)
        # The same slip has the same digest under every name
        digest = pushed[0].digest
        names = ",".join(f"{each.repository}:{tag}" for each in pushed for tag in each.tags)
        return cls(slip=path, digest=digest, metadata=Metadata(digest=digest, names=names))

    @field_serializer("metadata")
    def _json(self, metadata: Metadata | None) -> str | None:
        """
        An output is text, so the metadata is JSON.
        """
        return metadata.model_dump_json() if metadata else None

    def write(self, path: Path) -> None:
        """
        Add the outputs to the file GitHub reads them from.
        """
        outputs = self.model_dump(mode="json", exclude_none=True)
        with path.open("a", encoding="utf-8") as file:
            file.writelines(f"{name}={value}\n" for name, value in outputs.items())
