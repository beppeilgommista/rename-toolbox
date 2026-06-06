from pathlib import Path
from uuid import uuid4
from rename_toolbox.core.model import RenamePlanItem


class RenameExecutionError(RuntimeError):
    pass


def execute_plan(plan: list[RenamePlanItem]) -> None:
    invalid = [item for item in plan if not item.is_valid]
    if invalid:
        raise RenameExecutionError("Il piano contiene errori: rinomina annullata")

    changes = [item for item in plan if item.source != item.target]
    temp_pairs: list[tuple[Path, Path]] = []

    try:
        for item in changes:
            temp = item.source.parent / f".rename-toolbox-{uuid4().hex}.tmp"
            item.source.rename(temp)
            temp_pairs.append((temp, item.target))

        for temp, target in temp_pairs:
            temp.rename(target)

    except Exception as exc:
        raise RenameExecutionError(f"Errore durante la rinomina: {exc}") from exc
