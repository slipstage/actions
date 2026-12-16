"""
The actions' outputs.
"""

from collections.abc import Sequence
from typing import Self

from pydantic import BaseModel, FilePath, field_serializer
from slipstage.registry import Digest
from slipstage.stages.export import Slip
from slipstage.stages.push import Pushed

from actions.models.metadata import Metadata


class Outputs(BaseModel):
    """
    The outputs. Each is only set if there's something to say.
    """

    slip: FilePath | None = None
    digest: Digest | None = None
    metadata: Metadata | None = None

    @classmethod
    def of(cls, pushed: Sequence[Pushed], slip: Slip | None = None) -> Self:
        """
        The outputs for what was pushed, which has the same digest under every name, and a slip that was built.
        """
        path = slip.path.resolve() if slip else None
        if not pushed:
            return cls(slip=path)
        digest = pushed[0].digest
        names = ",".join(f"{each.repository}:{tag}" for each in pushed for tag in each.tags)
        return cls(slip=path, digest=digest, metadata=Metadata(digest=digest, names=names))

    @field_serializer("metadata")
    def _json(self, metadata: Metadata | None) -> str | None:
        """
        An output is text, so the metadata is JSON.
        """
        return metadata.model_dump_json() if metadata else None
