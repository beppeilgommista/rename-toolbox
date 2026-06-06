from pathlib import Path
from rename_toolbox.core.rules import RenameRules, apply_rules


def test_replace_prefix_suffix_numbering_extension():
    rules = RenameRules(
        replace_from="old",
        replace_to="new",
        prefix="pre_",
        suffix="_suf",
        numbering_enabled=True,
        numbering_start=1,
        numbering_padding=3,
        numbering_separator="_",
        extension="md",
    )
    assert apply_rules(Path("old-file.txt"), rules, 0) == "001_pre_new-file_suf.md"
