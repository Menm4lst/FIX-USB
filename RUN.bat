@echo off
:: ====================================
:: Antware-Fix-USB Launcher v1.0
:: ====================================

title Antware-Fix-USB Launcher

:: Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo.
    echo [ERROR] Python no esta instalado
    echo.
    echo Descarga Python desde: https://www.python.org/downloads/
    echo Marca "Add Python to PATH" durante la instalacion
    echo.
    pause
    exit /b 1
)

:: Ejecutar script
cls
python "%~dp0fix_usb_antware.py"

:: Pausa solo si hay error
if errorlevel 1 (
    echo.
    echo [!] El script termino con errores
    pause
)
