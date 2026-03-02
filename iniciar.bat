@echo off
chcp 65001 >nul
title Sistema de Soporte Técnico - Colegio

echo ==========================================
echo   SISTEMA DE SOPORTE TECNICO
echo   Colegio - Intranet
echo ==========================================
echo.

REM Verificar si existe el entorno virtual
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] No se encontro el entorno virtual.
    echo.
    echo Para instalar:
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo [1/3] Activando entorno virtual...
call venv\Scripts\activate

echo [2/3] Verificando instalacion...
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo [ERROR] Dependencias no instaladas.
    echo Ejecute: pip install -r requirements.txt
    pause
    exit /b 1
)

echo [3/3] Iniciando servidor...
echo.
echo ==========================================
echo   SERVIDOR INICIADO
echo ==========================================
echo.
echo Accede localmente:     http://localhost:8000
echo Accede desde la red:   http://%COMPUTERNAME%:8000
echo Panel admin:           http://localhost:8000/admin
echo.
echo Para detener: Presiona Ctrl+C
echo.
echo ==========================================
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1

echo.
echo Servidor detenido.
pause
