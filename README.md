# Rename Toolbox

Prototype leggero per rinomina massiva su Linux/KDE, ispirato al workflow di Bulk Rename Utility.

## Stato

Prototipo iniziale:

- GUI Qt6/PySide6
- caricamento file/cartelle da riga comando
- tabella con nome attuale, nuovo nome e stato
- preview live
- tool implementati:
  - Replace semplice
  - Prefisso
  - Suffisso
  - Numerazione progressiva
  - Cambio estensione
- validazione base:
  - nome vuoto
  - duplicati nella selezione
  - destinazione già esistente
- rename in due fasi con nomi temporanei
- integrazione KDE/Dolphin tramite service menu

## Requisiti

- Python 3.10+
- PySide6

Su Ubuntu/TUXEDO OS/KDE Neon puoi iniziare con:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
rename-toolbox
```

Oppure senza installazione:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install PySide6
python -m rename_toolbox
```

## Uso rapido

```bash
rename-toolbox /percorso/file1.txt /percorso/file2.txt
```

Oppure seleziona file in Dolphin e usa il service menu dopo l'installazione.

## Installazione service menu KDE utente

Dopo aver installato il comando `rename-toolbox`:

```bash
mkdir -p ~/.local/share/kio/servicemenus
cp kde/rename-toolbox.desktop ~/.local/share/kio/servicemenus/
chmod +x ~/.local/share/kio/servicemenus/rename-toolbox.desktop
```

Riavvia Dolphin se la voce non compare subito.

## Struttura

```text
rename-toolbox/
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── kde/
│   └── rename-toolbox.desktop
├── rename_toolbox/
│   ├── __init__.py
│   ├── __main__.py
│   ├── app.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── model.py
│   │   ├── rules.py
│   │   ├── planner.py
│   │   ├── validator.py
│   │   └── executor.py
│   └── gui/
│       ├── __init__.py
│       └── main_window.py
└── tests/
    └── test_rules.py
```

## Nota sicurezza

Questo prototipo esegue rename reali. Prima di usarlo su dati importanti, testalo su copie.
