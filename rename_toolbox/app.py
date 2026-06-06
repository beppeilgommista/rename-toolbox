import sys
from PySide6.QtWidgets import QApplication
from rename_toolbox.gui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Rename Toolbox")
    app.setOrganizationName("Rename Toolbox")

    paths = sys.argv[1:]
    window = MainWindow(paths)
    window.resize(1100, 720)
    window.show()

    return app.exec()
