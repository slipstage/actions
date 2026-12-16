"""
Starting an action.
"""

import asyncio
import sys
from collections.abc import Callable, Coroutine

from loguru import logger
from pydantic import ValidationError
from slipstage.errors import SlipstageError

from actions import logs


def start(action: Callable[[], Coroutine[None, None, None]]) -> None:
    """
    Run an action with its logs set up. An error ends it with exit code 1.
    """
    logs.setup()
    try:
        asyncio.run(action())
    except ValidationError as exc:
        for problem in exc.errors():
            logger.error("{}", ": ".join(filter(None, [".".join(map(str, problem["loc"])), problem["msg"]])))
        sys.exit(1)
    except SlipstageError as exc:
        logger.error("{}", exc)
        sys.exit(1)
