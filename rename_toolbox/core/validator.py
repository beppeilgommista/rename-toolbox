from collections import Counter
from rename_toolbox.core.model import RenamePlanItem


def validate_plan(plan: list[RenamePlanItem]) -> list[RenamePlanItem]:
    target_counts = Counter(item.target for item in plan)
    result: list[RenamePlanItem] = []

    for item in plan:
        error = ""

        if not item.source.exists():
            error = "Il file sorgente non esiste"
        elif not item.target.name:
            error = "Nome destinazione vuoto"
        elif target_counts[item.target] > 1:
            error = "Nome destinazione duplicato nella selezione"
        elif item.target.exists() and item.target != item.source:
            error = "La destinazione esiste già"

        if error:
            result.append(RenamePlanItem(item.source, item.target, "ERROR", error))
        else:
            result.append(item)

    return result
