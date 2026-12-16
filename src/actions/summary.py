"""
The markdown summaries on the workflow run's page.
"""

from collections.abc import Iterable, Sequence

from slipstage.manifest import Manifest
from slipstage.stages.export import Exported
from slipstage.stages.push import Pushed


def built(manifest: Manifest, source: str, slip: Exported, pushed: Sequence[Pushed]) -> str:
    """
    What was built from the file at `source`, and where it was pushed.
    """
    return f"""\
## {" ".join(filter(None, [manifest.name, manifest.version]))}

{manifest.description}

- **source**: [slipstage.yaml]({source})
- **base**: `{manifest.from_}` for `{manifest.arch}`
- **size**: {slip.size.human_readable()}, or {slip.disk_size.human_readable()} uncompressed
- **pushed**: {_names(pushed)}
"""


def merged(sources: Iterable[str], pushed: Pushed) -> str:
    """
    What was merged, and where it was pushed.
    """
    return f"""\
## {pushed.repository}

- **merged**: {", ".join(f"`{source}`" for source in sources)}
- **pushed**: {_names([pushed])}
"""


def _names(pushed: Sequence[Pushed]) -> str:
    """
    Every name that was pushed, with its digest.
    """
    return ", ".join(f"`{each.repository}:{tag}@{each.digest}`" for each in pushed for tag in each.tags) or "-"
