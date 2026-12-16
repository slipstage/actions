"""
The merge-tags action's inputs.
"""

from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from slipstage.registry import Reference
from slipstage.stages.push import Target

from actions.models import Name, Split, by_repository


class Inputs(BaseSettings):
    """
    The tags to merge under, and the pushed slips to merge.
    """

    model_config = SettingsConfigDict(frozen=True, enable_decoding=False)

    tags: Split[Name] = Field(min_length=1, validation_alias="TAGS")
    sources: Split[Reference] = Field(min_length=1, validation_alias="SOURCES")

    @model_validator(mode="after")
    def _together(self) -> Self:
        """
        Reject tags in several repositories, as an index only lists slips from its own.
        """
        if len(by_repository(self.tags)) > 1:
            msg = "the tags need to be in one repository, where the sources are"
            raise ValueError(msg)
        return self

    @property
    def target(self) -> Target:
        """
        What to merge, and where to push it.
        """
        [(repository, tags)] = by_repository(self.tags).items()
        return Target(repository=repository, tags=tags, sources=self.sources)
