#!/bin/bash

echo "=========================================="
echo "   SISTEMA DE SOPORTE TECNICO"
echo "   Colegio - Intranet"
echo "=========================================="
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar si existe el entorno virtual
if [ ! -f "venv/bin/activate" ]; then
    echo -e "${RED}[ERROR] No se encontro el entorno virtual.${NC}"
    echo ""
    echo "Para instalar:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    echo ""
    exit 1
fi

echo -e "${GREEN}[1/3] Activando entorno virtual...${NC}"
source venv/bin/activate

echo -e "${GREEN}[2/3] Verificando instalacion...${NC}"
python -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Dependencias no instaladas.${NC}"
    echo "Ejecute: pip install -r requirements.txt"
    exit 1
fi

echo -e "${GREEN}[3/3] Iniciando servidor...${NC}"
echo ""
echo "=========================================="
echo "   SERVIDOR INICIADO"
echo "=========================================="
echo ""

# Obtener IP local
IP=$(hostname -I | awk '{print $1}')

echo "Accede localmente:     http://localhost:8000"
echo "Accede desde la red:   http://$IP:8000"
echo "Panel admin:           http://localhost:8000/admin"
echo ""
echo "Para detener: Presiona Ctrl+C"
echo ""
echo "=========================================="
echo ""

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1

echo ""
echo "Servidor detenido."
