# Local development (Windows / VS Code)

Open the repository root — the folder containing `pyproject.toml` — in VS Code. Run commands from this folder, not its parent directory.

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

## Install and run the optional dashboard

```powershell
python -m pip install -e ".[dev,dashboard]"
python -m streamlit run dashboard/app.py
```

Using `python -m streamlit` launches Streamlit through the active Python interpreter and helps avoid PATH/launcher mismatches.

Open the local URL printed by Streamlit. The dashboard presents deterministic fictional sample data only. It is read-only and is not connected to runtime agents, devices, credentials or networks.

### Dashboard rendering compatibility

The dashboard uses Streamlit-native metrics, containers, columns, progress bars, multiselect and expanders. It avoids pandas-backed `st.dataframe()` and `st.bar_chart()` rendering calls. This was changed after a Windows Application Control policy blocked a pandas vectorized DLL import during local dashboard rendering. This workaround changes the display implementation only; it does not change the core agent logic or make the dashboard live.

## Troubleshooting

- **No `pyproject.toml`:** change directory to the inner repository folder, or use VS Code's File → Open Folder to open the folder that contains it.
- **`pip.exe` blocked:** try `python -m pip ...` from the activated environment. If the Python executable itself is blocked, use an approved Python installation or ask the device administrator.
- **Streamlit command not found:** use `python -m streamlit run dashboard/app.py` after installing the dashboard extra.
- **Pandas DLL import blocked:** use the latest dashboard implementation from the repository; do not disable Windows Application Control or other device security controls.
- **Demo file not found:** confirm the terminal is at the repository root and run `Get-ChildItem examples`.
- **Wrong interpreter:** in VS Code, use Python: Select Interpreter and choose the repository's `.venv` interpreter.
