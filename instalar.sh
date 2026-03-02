#!/bin/bash

echo "=========================================="
echo "   INSTALADOR - SOPORTE TECNICO"
echo "   Colegio - Intranet"
echo "=========================================="
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR] Python3 no esta instalado.${NC}"
    echo "Instale Python3:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv"
    echo "  CentOS/RHEL:   sudo yum install python3"
    echo "  macOS:         brew install python3"
    exit 1
fi

echo -e "${GREEN}[OK] Python detectado:${NC}"
python3 --version
echo ""

echo -e "${GREEN}[1/5] Creando entorno virtual...${NC}"
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] No se pudo crear el entorno virtual.${NC}"
    exit 1
fi
echo -e "${GREEN}[OK] Entorno virtual creado.${NC}"
echo ""

echo -e "${GREEN}[2/5] Activando entorno virtual...${NC}"
source venv/bin/activate
echo -e "${GREEN}[OK] Entorno activado.${NC}"
echo ""

echo -e "${GREEN}[3/5] Actualizando pip...${NC}"
python -m pip install --upgrade pip
echo -e "${GREEN}[OK] Pip actualizado.${NC}"
echo ""

echo -e "${GREEN}[4/5] Instalando dependencias...${NC}"
echo "Esto puede tardar unos minutos..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Error instalando dependencias.${NC}"
    exit 1
fi
echo -e "${GREEN}[OK] Dependencias instaladas.${NC}"
echo ""

echo -e "${GREEN}[5/5] Configurando archivo de entorno...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}[OK] Archivo .env creado.${NC}"
    echo ""
    echo "=========================================="
    echo "   IMPORTANTE:"
    echo "=========================================="
    echo ""
    echo "Edite el archivo .env con su configuracion:"
    echo "  - Nombre del colegio"
    echo "  - Token de Telegram"
    echo "  - Chat ID de Telegram"
    echo "  - Contraseña de admin (opcional)"
    echo ""
    echo "Puede editarlo con: nano .env"
    echo ""
else
    echo -e "${GREEN}[OK] Archivo .env ya existe.${NC}"
fi

echo ""
echo "=========================================="
echo "   INSTALACION COMPLETADA"
echo "=========================================="
echo ""
echo "Para iniciar el servidor:"
echo "  1. Ejecutar: ./iniciar.sh"
echo "  2. O ejecutar: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
echo ""
echo "Para configurar Telegram:"
echo "  1. Buscar @BotFather en Telegram"
echo "  2. Crear un nuevo bot"
echo "  3. Copiar el token al archivo .env"
echo "  4. Obtener tu Chat ID"
echo "  5. Pegar el Chat ID en .env"
echo ""
echo "Documentacion completa en: docs/GUIA_INSTALACION.md"
echo ""

# Hacer scripts ejecutables
chmod +x iniciar.sh instalar.sh
