"""
The markdown summary on the workflow run's page.
"""

from collections.abc import Sequence
from pathlib import Path

from slipstage.manifest import Manifest
from slipstage.stages.export import Exported
from slipstage.stages.push import Pushed


def markdown(manifest: Manifest, source: str, slip: Exported, pushed: Sequence[Pushed]) -> str:
    """
    What was built from the file at `source`, and where it was pushed.
    """
    names = [f"`{each.repository}:{tag}@{each.digest}`" for each in pushed for tag in each.tags]
    return f"""\
## {" ".join(filter(None, [manifest.name, manifest.version]))}

{manifest.description}

- **source**: [slipstage.yaml]({source})
- **base**: `{manifest.from_}` for `{manifest.arch}`
- **size**: {slip.size.human_readable()}, or {slip.disk_size.human_readable()} uncompressed
- **pushed**: {", ".join(names) or "-"}
"""


def write(path: Path, text: str) -> None:
    """
    Add to the file GitHub reads the summary from.
    """
    with path.open("a", encoding="utf-8") as file:
        file.write(text)
