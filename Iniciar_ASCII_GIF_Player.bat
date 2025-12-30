@echo off
title ASCII GIF Player - CMD
echo Iniciando reproductor...
echo.

REM Ir a la ruta del .bat
cd /d %~dp0

REM Verificar Python
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo ❌ Python no esta instalado o no esta agregado al PATH.
    pause
    exit
)

REM Ejecutar programa
python main.py

echo.
echo Programa finalizado.
pause
