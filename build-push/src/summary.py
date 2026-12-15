"""
The markdown summary on the workflow run's page.
"""

from collections.abc import Iterable, Sequence
from pathlib import Path

from slipstage.manifest import Manifest
from slipstage.stages.export import Exported
from slipstage.stages.push import Pushed


def markdown(manifest: Manifest, slip: Exported, pushed: Sequence[Pushed]) -> str:
    """
    What was built, and where it was pushed.
    """
    sections = [
        f"### {manifest.name}",
        _table(
            ("slip", "version", "base", "arch", "size", "disk"),
            [
                (
                    f"`{slip.path.name}`",
                    manifest.version or "",
                    f"`{manifest.from_}`",
                    f"`{manifest.arch}`",
                    slip.size.human_readable(),
                    slip.disk_size.human_readable(),
                )
            ],
        ),
    ]
    if pushed:
        rows = [(f"`{each.repository}:{tag}`", f"`{each.digest}`") for each in pushed for tag in each.tags]
        sections.append(_table(("pushed", "digest"), rows))
    return "\n\n".join(sections) + "\n"


def write(path: Path, text: str) -> None:
    """
    Add to the file GitHub reads the summary from.
    """
    with path.open("a", encoding="utf-8") as file:
        file.write(text)


def _table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    """
    A markdown table. A `|` in a cell is escaped, as it would end the cell.
    """
    lines = [header, ["---"] * len(header), *([cell.replace("|", "\\|") for cell in row] for row in rows)]
    return "\n".join(f"| {' | '.join(line)} |" for line in lines)
