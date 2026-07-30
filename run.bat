@echo off
REM Helper script to launch hsclient on Windows

where uv >nul 2>nul
if %ERRORLEVEL% == 0 (
    echo Starting hsclient with uv...
    uv run hsclient %*
) else (
    if not exist .venv (
        echo Creating Python virtual environment...
        python -m venv .venv
        call .venv\Scripts\activate.bat
        pip install -e .
    )
    echo Starting hsclient...
    .venv\Scripts\hsclient.exe %*
)
