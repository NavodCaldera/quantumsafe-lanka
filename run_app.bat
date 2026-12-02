@echo off
REM QuantumSafe Lanka - start the web UI (creates the virtual environment on first run)
cd /d "%~dp0"
if not exist .venv (
  python -m venv .venv
  .venv\Scripts\python -m pip install experta==1.9.4 --no-deps
  .venv\Scripts\python -m pip install -r requirements.txt
)
.venv\Scripts\streamlit run app.py
