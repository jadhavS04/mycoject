# Local development (Windows / VS Code)

Open the repository root — the folder containing `pyproject.toml` — in VS Code.

## Create and activate a virtual environment

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If PowerShell activation is restricted by your organization's policy, use an approved terminal or interpreter configuration rather than disabling security controls.

## Install the package and development tools

```powershell
python -m pip install -e ".[dev]"
```

## Run the reference demo and tests

```powershell
python examples/uav_fleet_demo.py
python -m pytest
python -m pytest --cov=mycoject --cov-report=term-missing
```

## Run the optional dashboard

```powershell
python -m pip install -e ".[dev,dashboard]"
streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit. The dashboard displays fictional sample data only; it is not connected to real agents or equipment.

## Troubleshooting

- **No `pyproject.toml`:** change directory to the inner repository folder, or use VS Code's File → Open Folder to open the folder that contains it.
- **`pip.exe` blocked:** try `python -m pip ...` from the activated environment. If the Python executable itself is blocked, use an approved Python installation or ask the device administrator.
- **Demo file not found:** confirm the terminal is at the repository root and run `Get-ChildItem examples`.
- **Wrong interpreter:** in VS Code, use Python: Select Interpreter and choose the repository's `.venv` interpreter.
