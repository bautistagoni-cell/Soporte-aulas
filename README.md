# 🎓 Sistema de Soporte Técnico para Colegios

Aplicación web interna (intranet) para gestión de tickets de soporte técnico en instituciones educativas.

## ✨ Características

- 📝 **Formulario simple** para docentes - sin login requerido
- 🔔 **Notificaciones instantáneas** vía Telegram
- 📊 **Panel de administración** en tiempo real
- 🏷️ **Estados de tickets**: Nuevo → En Proceso → Resuelto
- 📱 **Responsive** - funciona en PC, tablet y móvil
- 💾 **Base de datos SQLite** - sin configuración compleja
- 🔒 **Autenticación JWT** para administradores
- 📤 **Exportación a CSV** para reportes
- 🔄 **Auto-refresh** del panel cada 30 segundos

## 🚀 Inicio Rápido

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus configuraciones
```

### 3. Iniciar servidor
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 4. Acceder
- **Docentes**: http://localhost:8000
- **Admin**: http://localhost:8000/admin
  - Usuario: `admin`
  - Contraseña: `admin123`

## 📁 Estructura del Proyecto

```
soporte-colegio/
├── app/
│   ├── main.py           # Aplicación FastAPI
│   ├── config.py         # Configuración
│   ├── database.py       # Modelos SQLite
│   ├── auth.py           # Autenticación
│   └── notifications.py  # Telegram/Email
├── templates/            # HTML templates
├── static/              # CSS/JS
├── docs/                # Documentación
├── .env.example         # Configuración de ejemplo
└── requirements.txt     # Dependencias
```

## 📚 Documentación

- [Guía de Instalación](docs/GUIA_INSTALACION.md) - Paso a paso completo
- [Guía de Uso](docs/GUIA_USO.md) - Para docentes y técnicos
- [Checklist de Pruebas](docs/CHECKLIST_PRUEBAS.md) - Verificación del sistema

## 🔧 Requisitos

- Python 3.9+
- Windows/Linux/macOS
- Conexión de red local (LAN/WiFi)

## 🛡️ Seguridad

- Contraseñas hasheadas con bcrypt
- Tokens JWT con expiración
- Sanitización de inputs
- Protección contra SQL Injection y XSS

## 📄 Licencia

MIT License - Libre para uso educativo.

---

**Desarrollado para colegios e instituciones educativas** 🏫
