# Inventory Management System — Tkinter Desktop App

An intermediate-level Python desktop application with a Tkinter GUI and local JSON storage.

## Features
- Dashboard with product count, total units, stock value, and low-stock count
- Add, view, search, update, and delete products
- Stock IN and Stock OUT with quantity validation
- Prevent negative inventory
- Low-stock report
- Stock movement history
- Automatic JSON file creation and saving
- No MySQL, database server, or third-party package required

## Requirements
- Python 3.10+
- Tkinter (usually included with the standard Python installer)

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted project folder in PyCharm.
3. Open Terminal in that folder.
4. Run:

```powershell
python main.py
```

If `python` is not recognized, try `py main.py`.

## Data storage
The application creates `data/inventory.json` automatically on first run. Product and stock movement data remain saved after closing the application. Do not delete this file unless you intend to reset the inventory.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Folder structure

```text
inventory_management_system_tkinter/
├── app/
│   ├── __init__.py
│   ├── dialogs.py
│   ├── gui.py
│   └── inventory.py
├── data/
│   └── .gitkeep
├── tests/
│   └── test_inventory.py
├── .gitignore
├── main.py
├── README.md
├── requirements.txt
└── software_metaphor_log.md
```
