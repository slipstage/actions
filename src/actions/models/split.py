"""
Inputs with several values.
"""

from typing import Annotated, Any

from pydantic import BeforeValidator


def _split(value: Any) -> Any:
    """
    Split text at commas and white space.
    """
    return value.replace(",", " ").split() if isinstance(value, str) else value


type Split[T] = Annotated[list[T], BeforeValidator(_split)]
"""
A list separated by commas or new lines.
"""
