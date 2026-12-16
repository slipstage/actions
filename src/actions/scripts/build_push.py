"""
Builds a slip from slipstage.yaml and pushes it.
"""

from pathlib import Path

from slipstage.engine.client import connect
from slipstage.stages import build, check, disk, export, push
from slipstage.stages.push import Target, with_version

from actions import summary
from actions.inputs.build_push import Inputs
from actions.models import Outputs, by_repository
from actions.workflow import Workflow


async def run() -> None:
    """
    Build the slip, push it if asked to, and report both.
    """
    inputs, workflow = Inputs(), Workflow()
    path, manifest = check.run(Path(), inputs.arch)
    async with connect(inputs.engine, inputs.engine_url) as connection:
        # slipstage logs each line as it comes
        async for _ in build.run(connection, manifest, inputs.registry, no_cache=inputs.no_cache):
            pass
        async with disk.new(connection, manifest, inputs.registry) as volume:
            async for _ in disk.run(connection, manifest, volume):
                pass
            slip = await export.run(connection, manifest, volume, Path())
    pushed = []
    for repository, tags in by_repository(inputs.tags).items() if inputs.push else []:
        target = Target(repository=repository, tags=with_version(manifest.version, tags, inputs.arch) or ["latest"])
        pushed.append(await push.run(manifest, slip, target))
    workflow.finish(Outputs.of(pushed, slip), summary.built(manifest, workflow.link(path), slip, pushed))
