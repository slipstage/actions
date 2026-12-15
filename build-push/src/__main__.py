"""
Builds a slip from slipstage.yaml and pushes it.
"""

import asyncio
import sys
from pathlib import Path

from loguru import logger
from pydantic import ValidationError
from slipstage.engine.client import connect
from slipstage.errors import SlipstageError
from slipstage.stages import build, check, disk, export, push
from slipstage.stages.push import Target

import logs
import summary
from models import Outputs
from settings import Inputs


async def run(inputs: Inputs) -> None:
    """
    Build the slip, push it if asked to, and write the outputs and the summary.
    """
    path, manifest = check.run(Path())
    async with connect(inputs.engine, inputs.engine_url) as connection:
        # slipstage logs each line as it comes
        async for _ in build.run(connection, manifest, inputs.registry, no_cache=inputs.no_cache):
            pass
        async with disk.new(connection, manifest, inputs.registry) as volume:
            async for _ in disk.run(connection, manifest, volume):
                pass
            slip = await export.run(connection, manifest, volume, Path())
    pushed = []
    for name in inputs.tags if inputs.push else []:
        target = Target(repository=name.repository, tags=[name.tag or manifest.version or "latest"])
        pushed.append(await push.run(manifest, slip, target))
    Outputs.of(slip, pushed).write(inputs.output)
    summary.write(inputs.summary, summary.markdown(manifest, inputs.link(path), slip, pushed))


def main() -> None:
    """
    Run the action. An error ends it with exit code 1.
    """
    logs.setup()
    try:
        asyncio.run(run(Inputs()))
    except ValidationError as exc:
        for problem in exc.errors():
            logger.error("{}", ": ".join(filter(None, [".".join(map(str, problem["loc"])), problem["msg"]])))
        sys.exit(1)
    except SlipstageError as exc:
        logger.error("{}", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
