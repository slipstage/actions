"""
Merges pushed slips of several architectures under one tag.
"""

from slipstage.stages import push

from actions import summary
from actions.inputs.merge_tags import Inputs
from actions.models import Outputs
from actions.workflow import Workflow


async def run() -> None:
    """
    Merge the slips and report it.
    """
    target, workflow = Inputs().target, Workflow()
    pushed = await push.merge(target)
    workflow.finish(Outputs.of([pushed]), summary.merged(target.sources, pushed))
