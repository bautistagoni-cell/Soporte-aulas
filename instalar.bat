@echo off
chcp 65001 >nul
title Instalador - Sistema de Soporte Tecnico

echo ==========================================
echo   INSTALADOR - SOPORTE TECNICO
echo   Colegio - Intranet
echo ==========================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado.
    echo Descargue Python desde: https://python.org
    echo IMPORTANTE: Marcar "Add Python to PATH" durante la instalacion.
    pause
    exit /b 1
)

echo [OK] Python detectado:
python --version
echo.

echo [1/5] Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno virtual.
    pause
    exit /b 1
)
echo [OK] Entorno virtual creado.
echo.

echo [2/5] Activando entorno virtual...
call venv\Scripts\activate
echo [OK] Entorno activado.
echo.

echo [3/5] Actualizando pip...
python -m pip install --upgrade pip
echo [OK] Pip actualizado.
echo.

echo [4/5] Instalando dependencias...
echo Esto puede tardar unos minutos...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Error instalando dependencias.
    pause
    exit /b 1
)
echo [OK] Dependencias instaladas.
echo.

echo [5/5] Configurando archivo de entorno...
if not exist ".env" (
    copy .env.example .env
    echo [OK] Archivo .env creado.
    echo.
    echo ==========================================
    echo   IMPORTANTE:
    echo ==========================================
    echo.
    echo Edite el archivo .env con su configuracion:
    echo   - Nombre del colegio
    echo   - Token de Telegram
    echo   - Chat ID de Telegram
    echo   - Contraseña de admin (opcional)
    echo.
    echo Puede editarlo con Bloc de notas.
    echo.
) else (
    echo [OK] Archivo .env ya existe.
)

echo.
echo ==========================================
echo   INSTALACION COMPLETADA
echo ==========================================
echo.
echo Para iniciar el servidor:
echo   1. Ejecutar: iniciar.bat
echo   2. O ejecutar: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
echo.
echo Para configurar Telegram:
echo   1. Buscar @BotFather en Telegram
echo   2. Crear un nuevo bot
echo   3. Copiar el token al archivo .env
echo   4. Obtener tu Chat ID
echo   5. Pegar el Chat ID en .env
echo.
echo Documentacion completa en: docs\GUIA_INSTALACION.md
echo.
pause
