@echo off
cd /d "%~dp0"
start "PickleClass" /min powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve.ps1"
