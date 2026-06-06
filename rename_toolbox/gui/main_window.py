from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from rename_toolbox.core.executor import RenameExecutionError, execute_plan
from rename_toolbox.core.model import RenamePlanItem
from rename_toolbox.core.planner import build_plan
from rename_toolbox.core.rules import RenameRules


class MainWindow(QMainWindow):
    def __init__(self, initial_paths: list[str] | None = None):
        super().__init__()
        self.setWindowTitle("Rename Toolbox")
        self.paths: list[Path] = [Path(p) for p in initial_paths or []]
        self.plan: list[RenamePlanItem] = []

        self._build_ui()
        self._connect_signals()
        self.refresh_preview()

    def _build_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)

        toolbar = QHBoxLayout()
        self.add_files_button = QPushButton("Aggiungi file")
        self.add_folder_button = QPushButton("Aggiungi cartella")
        self.clear_button = QPushButton("Svuota")
        toolbar.addWidget(self.add_files_button)
        toolbar.addWidget(self.add_folder_button)
        toolbar.addWidget(self.clear_button)
        toolbar.addStretch(1)
        root.addLayout(toolbar)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Percorso", "Nome attuale", "Nuovo nome", "Stato"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        root.addWidget(self.table, 1)

        rules_layout = QHBoxLayout()
        rules_layout.addWidget(self._build_replace_group())
        rules_layout.addWidget(self._build_add_group())
        rules_layout.addWidget(self._build_numbering_group())
        rules_layout.addWidget(self._build_extension_group())
        root.addLayout(rules_layout)

        bottom = QHBoxLayout()
        self.summary_label = QLabel("Pronto")
        self.rename_button = QPushButton("Rinomina")
        self.rename_button.setDefault(True)
        bottom.addWidget(self.summary_label)
        bottom.addStretch(1)
        bottom.addWidget(self.rename_button)
        root.addLayout(bottom)

        self.setCentralWidget(central)

    def _build_replace_group(self) -> QGroupBox:
        group = QGroupBox("Replace")
        layout = QFormLayout(group)
        self.replace_from = QLineEdit()
        self.replace_to = QLineEdit()
        layout.addRow("Cerca", self.replace_from)
        layout.addRow("Sostituisci", self.replace_to)
        return group

    def _build_add_group(self) -> QGroupBox:
        group = QGroupBox("Aggiungi")
        layout = QFormLayout(group)
        self.prefix = QLineEdit()
        self.suffix = QLineEdit()
        layout.addRow("Prefisso", self.prefix)
        layout.addRow("Suffisso", self.suffix)
        return group

    def _build_numbering_group(self) -> QGroupBox:
        group = QGroupBox("Numerazione")
        layout = QFormLayout(group)
        self.numbering_enabled = QCheckBox("Abilita")
        self.numbering_start = QSpinBox()
        self.numbering_start.setRange(0, 999999)
        self.numbering_start.setValue(1)
        self.numbering_padding = QSpinBox()
        self.numbering_padding.setRange(0, 12)
        self.numbering_padding.setValue(3)
        self.numbering_separator = QLineEdit("_")
        layout.addRow(self.numbering_enabled)
        layout.addRow("Start", self.numbering_start)
        layout.addRow("Padding", self.numbering_padding)
        layout.addRow("Separatore", self.numbering_separator)
        return group

    def _build_extension_group(self) -> QGroupBox:
        group = QGroupBox("Estensione")
        layout = QFormLayout(group)
        self.extension = QLineEdit()
        self.extension.setPlaceholderText("lascia vuoto = invariata")
        layout.addRow("Nuova estensione", self.extension)
        return group

    def _connect_signals(self) -> None:
        self.add_files_button.clicked.connect(self.add_files)
        self.add_folder_button.clicked.connect(self.add_folder)
        self.clear_button.clicked.connect(self.clear_files)
        self.rename_button.clicked.connect(self.rename_files)

        widgets = [
            self.replace_from,
            self.replace_to,
            self.prefix,
            self.suffix,
            self.numbering_enabled,
            self.numbering_start,
            self.numbering_padding,
            self.numbering_separator,
            self.extension,
        ]
        for widget in widgets:
            if hasattr(widget, "textChanged"):
                widget.textChanged.connect(self.refresh_preview)
            if hasattr(widget, "valueChanged"):
                widget.valueChanged.connect(self.refresh_preview)
            if hasattr(widget, "stateChanged"):
                widget.stateChanged.connect(self.refresh_preview)

    def current_rules(self) -> RenameRules:
        return RenameRules(
            replace_from=self.replace_from.text(),
            replace_to=self.replace_to.text(),
            prefix=self.prefix.text(),
            suffix=self.suffix.text(),
            numbering_enabled=self.numbering_enabled.isChecked(),
            numbering_start=self.numbering_start.value(),
            numbering_padding=self.numbering_padding.value(),
            numbering_separator=self.numbering_separator.text(),
            extension=self.extension.text(),
        )

    def add_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Seleziona file")
        self.paths.extend(Path(f) for f in files)
        self._deduplicate_paths()
        self.refresh_preview()

    def add_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Seleziona cartella")
        if folder:
            self.paths.append(Path(folder))
            self._deduplicate_paths()
            self.refresh_preview()

    def clear_files(self) -> None:
        self.paths.clear()
        self.refresh_preview()

    def _deduplicate_paths(self) -> None:
        seen = set()
        result = []
        for path in self.paths:
            if path not in seen:
                seen.add(path)
                result.append(path)
        self.paths = result

    def refresh_preview(self) -> None:
        self.plan = build_plan(self.paths, self.current_rules())
        self.table.setRowCount(len(self.plan))

        error_count = 0
        changed_count = 0

        for row, item in enumerate(self.plan):
            values = [
                str(item.source.parent),
                item.old_name,
                item.new_name,
                item.error or item.status,
            ]
            for col, value in enumerate(values):
                cell = QTableWidgetItem(value)
                cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
                if item.error:
                    cell.setToolTip(item.error)
                self.table.setItem(row, col, cell)

            if item.error:
                error_count += 1
            if item.source != item.target:
                changed_count += 1

        self.rename_button.setEnabled(bool(self.plan) and error_count == 0 and changed_count > 0)
        self.summary_label.setText(
            f"Elementi: {len(self.plan)} - Modifiche: {changed_count} - Errori: {error_count}"
        )

    def rename_files(self) -> None:
        changed_count = sum(1 for item in self.plan if item.source != item.target)
        answer = QMessageBox.question(
            self,
            "Conferma rinomina",
            f"Vuoi rinominare {changed_count} elementi?",
        )
        if answer != QMessageBox.Yes:
            return

        try:
            execute_plan(self.plan)
        except RenameExecutionError as exc:
            QMessageBox.critical(self, "Errore", str(exc))
            self.refresh_preview()
            return

        self.paths = [item.target for item in self.plan]
        self.refresh_preview()
        QMessageBox.information(self, "Completato", "Rinomina completata.")
