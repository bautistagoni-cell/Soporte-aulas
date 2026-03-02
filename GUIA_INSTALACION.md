# Guía de Instalación - Sistema de Soporte Técnico

## 📋 Requisitos del Sistema

### Hardware Recomendado (Servidor)
- **Mini PC o PC antigua**: Intel i3 o superior / AMD equivalente
- **RAM**: 4 GB mínimo (8 GB recomendado)
- **Almacenamiento**: 10 GB libres
- **Red**: Conexión Ethernet cableada recomendada
- **Sistema Operativo**: Windows 10/11, Ubuntu 20.04+, o cualquier Linux

### Software Necesario
- Python 3.9 o superior
- pip (gestor de paquetes Python)
- Navegador web moderno (Chrome, Firefox, Edge)

---

## 🚀 Instalación Paso a Paso

### Paso 1: Instalar Python

#### Windows
1. Descargar Python desde [python.org](https://python.org)
2. Ejecutar el instalador
3. **IMPORTANTE**: Marcar "Add Python to PATH"
4. Verificar instalación:
   ```cmd
   python --version
   pip --version
   ```

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv -y
```

#### macOS
```bash
brew install python3
```

---

### Paso 2: Descargar y Configurar la Aplicación

1. **Copiar la carpeta** `soporte-colegio` al servidor (ej: `C:\soporte-colegio` o `/opt/soporte-colegio`)

2. **Abrir terminal** en la carpeta del proyecto:
   ```cmd
   cd C:\soporte-colegio
   ```

3. **Crear entorno virtual**:
   ```cmd
   python -m venv venv
   ```

4. **Activar entorno virtual**:
   
   Windows:
   ```cmd
   venv\Scripts\activate
   ```
   
   Linux/Mac:
   ```bash
   source venv/bin/activate
   ```

5. **Instalar dependencias**:
   ```cmd
   pip install -r requirements.txt
   ```

---

### Paso 3: Configurar Variables de Entorno

1. **Copiar archivo de ejemplo**:
   ```cmd
   copy .env.example .env
   ```
   (En Linux: `cp .env.example .env`)

2. **Editar archivo `.env`** con un editor de texto:

```ini
# --- Configuración Básica ---
HOST=0.0.0.0
PORT=8000

# --- Seguridad ---
# Generar nueva clave secreta (opcional):
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=tu-clave-secreta-aqui

# Cambiar contraseña de admin (por defecto: admin123)
# Para generar hash: python -c "from passlib.hash import bcrypt; print(bcrypt.hash('tu-password'))"
ADMIN_USERNAME=admin
ADMIN_HASHED_PASSWORD=$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW

# --- Notificaciones Telegram (RECOMENDADO) ---
TELEGRAM_ENABLED=true
TELEGRAM_BOT_TOKEN=tu-token-aqui
TELEGRAM_CHAT_ID=tu-chat-id-aqui

# --- Configuración del Colegio ---
COLEGIO_NOMBRE="Mi Institución Educativa"
```

---

### Paso 4: Configurar Notificaciones Telegram (Opción A - Recomendada)

#### 4.1 Crear el Bot
1. Abrir Telegram y buscar **@BotFather**
2. Enviar comando `/newbot`
3. Seguir instrucciones:
   - Nombre del bot: "Soporte Técnico Colegio"
   - Username: `soporte_colegio_bot` (debe terminar en _bot)
4. **Guardar el TOKEN** que te da BotFather

#### 4.2 Obtener tu Chat ID
1. Buscar tu bot en Telegram y enviarle un mensaje
2. Abrir en navegador:
   ```
   https://api.telegram.org/bot<TU_TOKEN>/getUpdates
   ```
3. Buscar `"chat":{"id":123456789` - ese número es tu **CHAT_ID**

#### 4.3 Configurar en .env
```ini
TELEGRAM_ENABLED=true
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrSTUvwxyz
TELEGRAM_CHAT_ID=123456789
```

---

### Paso 5: Configurar IP Fija en el Servidor

#### Windows
1. Abrir **Panel de Control > Redes > Centro de redes**
2. Click en **Cambiar configuración del adaptador**
3. Click derecho en adaptador Ethernet > **Propiedades**
4. Seleccionar **Protocolo de Internet versión 4 (TCP/IPv4)**
5. Click en **Propiedades**
6. Seleccionar **Usar la siguiente dirección IP**:
   ```
   Dirección IP: 192.168.1.100 (ejemplo)
   Máscara: 255.255.255.0
   Puerta de enlace: 192.168.1.1
   DNS: 192.168.1.1
   ```

#### Ubuntu/Debian (Netplan)
Editar `/etc/netplan/00-installer-config.yaml`:
```yaml
network:
  ethernets:
    eth0:
      dhcp4: no
      addresses:
        - 192.168.1.100/24
      gateway4: 192.168.1.1
      nameservers:
        addresses: [192.168.1.1, 8.8.8.8]
  version: 2
```
Aplicar: `sudo netplan apply`

---

### Paso 6: Configurar Firewall

#### Windows Defender Firewall
1. Abrir **Windows Defender Firewall**
2. Click en **Configuración avanzada**
3. **Reglas de entrada > Nueva regla**
4. Tipo: **Puerto**
5. Protocolo: **TCP**, Puerto: **8000**
6. Acción: **Permitir conexión**
7. Perfiles: Marcar todos
8. Nombre: "Soporte Técnico"

#### Linux (UFW)
```bash
sudo ufw allow 8000/tcp
sudo ufw reload
```

---

### Paso 7: Iniciar la Aplicación

#### Modo Desarrollo (para probar)
```cmd
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Modo Producción (recomendado)
```cmd
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

La aplicación estará disponible en:
- **Local**: http://localhost:8000
- **Red**: http://192.168.1.100:8000 (usar IP del servidor)

---

### Paso 8: Crear Servicio de Windows (Opcional - Recomendado)

Para que la app inicie automáticamente con Windows:

1. Crear archivo `soporte-service.vbs`:
```vbs
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c cd /d C:\soporte-colegio && venv\Scripts\activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000", 0, False
Set WshShell = Nothing
```

2. Mover a **Inicio de Windows**:
   - Win+R → `shell:startup`
   - Copiar el archivo .vbs

---

### Paso 9: Crear Accesos Directos en las PCs del Aula

En cada PC del colegio:

1. **Crear acceso directo en el escritorio**:
   - Click derecho > Nuevo > Acceso directo
   - Ubicación: `http://192.168.1.100:8000`
   - Nombre: "Soporte Técnico"

2. **Opcional - Modo Kiosco (Chrome)**:
   Crear acceso directo con:
   ```
   "C:\Program Files\Google\Chrome\Application\chrome.exe" --kiosk http://192.168.1.100:8000
   ```

---

## 🔧 Solución de Problemas

### Error: "No se puede acceder al sitio"
1. Verificar que el servidor esté encendido
2. Verificar IP del servidor: `ipconfig` (Windows) o `ip addr` (Linux)
3. Verificar firewall
4. Probar desde el servidor: http://localhost:8000

### Error: "Address already in use"
Otro programa usa el puerto 8000. Cambiar en `.env`:
```ini
PORT=8001
```

### No llegan notificaciones Telegram
1. Verificar TOKEN y CHAT_ID
2. Probar manualmente:
   ```
   https://api.telegram.org/bot<TOKEN>/sendMessage?chat_id=<CHAT_ID>&text=Test
   ```
3. Verificar conexión a internet (solo para Telegram)

### Error al instalar dependencias
```cmd
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

---

## 📁 Estructura del Proyecto

```
soporte-colegio/
├── app/
│   ├── __init__.py
│   ├── main.py           # Aplicación principal FastAPI
│   ├── config.py         # Configuración
│   ├── database.py       # Modelos y base de datos
│   ├── auth.py           # Autenticación JWT
│   └── notifications.py  # Sistema de notificaciones
├── templates/
│   ├── index.html        # Formulario docentes
│   ├── login.html        # Login admin
│   ├── admin.html        # Panel administración
│   └── error.html        # Página de error
├── static/               # Archivos estáticos (CSS, JS)
├── docs/                 # Documentación
├── .env                  # Variables de entorno (crear)
├── .env.example          # Ejemplo de configuración
├── requirements.txt      # Dependencias Python
└── soporte.db            # Base de datos SQLite (se crea automático)
```

---

## ✅ Verificación Post-Instalación

1. [ ] Servidor responde en http://localhost:8000
2. [ ] Servidor accesible desde otra PC en la red
3. [ ] Formulario de docentes funciona
4. [ ] Login de admin funciona (usuario: admin, pass: admin123)
5. [ ] Notificaciones Telegram llegan correctamente
6. [ ] Panel de admin muestra tickets
7. [ ] Cambio de estados funciona
8. [ ] Exportar CSV funciona

---

## 🆘 Soporte

Si tienes problemas:
1. Revisar logs en archivo `soporte.log`
2. Verificar configuración en `.env`
3. Consultar la Guía de Uso para docentes y administradores
