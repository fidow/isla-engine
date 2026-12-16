@echo off
cd /d "%~dp0"
python editor\servidor.py --abrir
if errorlevel 1 pause
