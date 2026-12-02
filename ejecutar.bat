@echo off
rem Abre el panel del monitor con el Python del entorno virtual
cd /d "%~dp0"
".venv\Scripts\python.exe" app.py
if errorlevel 1 pause
