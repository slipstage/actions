"""
The metadata output.
"""

from pydantic import BaseModel, ConfigDict, Field
from slipstage.registry import Digest


class Metadata(BaseModel):
    """
    What was pushed, with docker/build-push-action's keys.
    """

    model_config = ConfigDict(serialize_by_alias=True)

    digest: Digest = Field(serialization_alias="containerimage.digest")
    names: str = Field(serialization_alias="image.name")
