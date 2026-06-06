from pathlib import Path
from rename_toolbox.core.model import RenameItem, RenamePlanItem
from rename_toolbox.core.rules import RenameRules, apply_rules
from rename_toolbox.core.validator import validate_plan


def build_plan(paths: list[str | Path], rules: RenameRules) -> list[RenamePlanItem]:
    items = [RenameItem(Path(p)) for p in paths]
    plan: list[RenamePlanItem] = []

    for index, item in enumerate(items):
        new_name = apply_rules(item.path, rules, index)
        target = item.parent / new_name
        plan.append(RenamePlanItem(source=item.path, target=target))

    return validate_plan(plan)
