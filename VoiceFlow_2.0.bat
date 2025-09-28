@echo off
title VoiceFlow 2.0 - Dev Assistant
cd /d "%~dp0"
echo.
echo ========================================
echo   VoiceFlow 2.0 - Dev Assistant
echo ========================================
echo Iniciando aplicacion...
echo.
uv run voiceflow_2.py
if errorlevel 1 (
    echo.
    echo ERROR: No se pudo ejecutar VoiceFlow 2.0
    echo Verifica que las dependencias esten instaladas: uv sync
    echo.
    pause
)