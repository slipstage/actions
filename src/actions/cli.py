"""
The commands that the `action.yml` files call. Only start the scripts.
"""

from actions.scripts import build_push, merge_tags
from actions.start import start


def build_push_action() -> None:
    """
    Build a slip from slipstage.yaml and push it.
    """
    start(build_push.run)


def merge_tags_action() -> None:
    """
    Merge pushed slips of several architectures under one tag.
    """
    start(merge_tags.run)
