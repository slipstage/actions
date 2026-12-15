"""
The workflow's log: slipstage's logs, what the build prints, and annotations for warnings and errors.
"""

import sys
from typing import TYPE_CHECKING

from loguru import logger
from slipstage.logger import DEBUG_FORMAT

if TYPE_CHECKING:
    from loguru import Message, Record


def setup() -> None:
    """
    Show all of slipstage's logs, and annotate the workflow run with warnings and errors.
    """
    logger.remove()
    logger.enable("slipstage")
    logger.add(sys.stderr, level="DEBUG", format=_line, filter=_plain, colorize=True)
    logger.add(_annotate, level="WARNING")


def _plain(record: "Record") -> bool:
    """
    Whether this isn't shown as an annotation.
    """
    return record["level"].no < logger.level("WARNING").no


def _line(record: "Record") -> str:
    """
    The format of a line. What the build prints stays as it is.
    """
    return "{message}\n" if record["extra"].get("output") else f"{DEBUG_FORMAT}\n"


def _annotate(message: "Message") -> None:
    """
    Print a workflow command. `%` and new lines are escaped, as GitHub asks.
    """
    record = message.record
    kind = "warning" if record["level"].name == "WARNING" else "error"
    text = record["message"].replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::{kind}::{text}", file=sys.stderr, flush=True)
