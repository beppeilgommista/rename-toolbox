from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RenameRules:
    replace_from: str = ""
    replace_to: str = ""
    prefix: str = ""
    suffix: str = ""
    numbering_enabled: bool = False
    numbering_start: int = 1
    numbering_padding: int = 3
    numbering_separator: str = "_"
    extension: str = ""


def split_name(path: Path) -> tuple[str, str]:
    if path.is_dir():
        return path.name, ""
    suffix = path.suffix
    if suffix:
        return path.name[:-len(suffix)], suffix[1:]
    return path.name, ""


def apply_rules(path: Path, rules: RenameRules, index: int) -> str:
    stem, ext = split_name(path)

    name = stem

    if rules.replace_from:
        name = name.replace(rules.replace_from, rules.replace_to)

    if rules.prefix:
        name = f"{rules.prefix}{name}"

    if rules.suffix:
        name = f"{name}{rules.suffix}"

    if rules.numbering_enabled:
        number = rules.numbering_start + index
        number_text = str(number).zfill(max(0, rules.numbering_padding))
        name = f"{number_text}{rules.numbering_separator}{name}"

    final_ext = ext
    if rules.extension:
        final_ext = rules.extension.lstrip(".")

    if final_ext:
        return f"{name}.{final_ext}"
    return name
