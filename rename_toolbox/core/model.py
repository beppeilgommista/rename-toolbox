from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RenameItem:
    path: Path

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def parent(self) -> Path:
        return self.path.parent


@dataclass(frozen=True)
class RenamePlanItem:
    source: Path
    target: Path
    status: str = "OK"
    error: str = ""

    @property
    def old_name(self) -> str:
        return self.source.name

    @property
    def new_name(self) -> str:
        return self.target.name

    @property
    def is_valid(self) -> bool:
        return self.status == "OK" and not self.error
