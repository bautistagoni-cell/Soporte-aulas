# Arquitectura del Sistema

## 🏗️ Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                         RED LOCAL (LAN)                          │
│                    192.168.1.0/24 (ejemplo)                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │   Aula 1    │    │   Aula 2    │    │   Aula N    │          │
│  │  (Docente)  │    │  (Docente)  │    │  (Docente)  │          │
│  │             │    │             │    │             │          │
│  │ Navegador   │    │ Navegador   │    │ Navegador   │          │
│  │  ┌─────┐    │    │  ┌─────┐    │    │  ┌─────┐    │          │
│  │  │Form │───┐│    │  │Form │───┐│    │  │Form │───┐│          │
│  │  └─────┘   ││    │  └─────┘   ││    │  └─────┘   ││          │
│  └────────────┼┘    └────────────┼┘    └────────────┼┘          │
│               │                  │                  │            │
│               └──────────────────┴──────────────────┘            │
│                                  │                               │
│                                  ▼                               │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    SERVIDOR (Mini PC)                    │    │
│  │                   192.168.1.100:8000                     │    │
│  │                                                          │    │
│  │  ┌─────────────────────────────────────────────────────┐ │    │
│  │  │              Python + FastAPI                        │ │    │
│  │  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │ │    │
│  │  │  │   Routes    │  │    Auth     │  │     DB      │  │ │    │
│  │  │  │  /api/      │  │    JWT      │  │   SQLite    │  │ │    │
│  │  │  │  /admin/    │  │   Cookies   │  │  soporte.db │  │ │    │
│  │  │  └─────────────┘  └─────────────┘  └─────────────┘  │ │    │
│  │  └─────────────────────────────────────────────────────┘ │    │
│  │                           │                              │    │
│  │  ┌────────────────────────┼─────────────────────────┐    │    │
│  │  │    Notificaciones     │                         │    │    │
│  │  │  ┌──────────────┐    │    ┌──────────────┐     │    │    │
│  │  │  │   Telegram   │◄───┘    │    Email     │     │    │    │
│  │  │  │    Bot API   │         │    SMTP      │     │    │    │
│  │  │  └──────────────┘         └──────────────┘     │    │    │
│  │  └─────────────────────────────────────────────────┘    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                              │                                   │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              TÉCNICO / ADMINISTRADOR                     │    │
│  │                                                          │    │
│  │  ┌─────────────────────────────────────────────────────┐ │    │
│  │  │           Panel de Administración                    │ │    │
│  │  │  - Lista de tickets en tiempo real                  │ │    │
│  │  │  - Cambio de estados                                │ │    │
│  │  │  - Filtros y búsqueda                               │ │    │
│  │  │  - Exportar a CSV                                   │ │    │
│  │  └─────────────────────────────────────────────────────┘ │    │
│  │                                                          │    │
│  │  ┌─────────────────────────────────────────────────────┐ │    │
│  │  │           Notificaciones Telegram                    │ │    │
│  │  │  "Nuevo ticket: Proyector - Aula 12"                │ │    │
│  │  └─────────────────────────────────────────────────────┘ │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Flujo de Datos

### 1. Creación de Ticket (Docente)

```
Docente (Aula)
    │
    │ POST /api/tickets
    │ {docente, curso, aula, tipo_problema, descripcion}
    ▼
FastAPI Server
    │
    ├─► Validar datos
    ├─► Sanitizar inputs
    ├─► Guardar en SQLite
    │
    ├─► Enviar notificación Telegram (async)
    │   POST https://api.telegram.org/bot<TOKEN>/sendMessage
    │
    └─► Responder al cliente
        {success: true, ticket_id: 42}
```

### 2. Consulta de Tickets (Admin)

```
Admin (Panel)
    │
    │ GET /admin/tickets?estado=nuevo
    │ Cookie: access_token=Bearer <JWT>
    ▼
FastAPI Server
    │
    ├─► Verificar JWT
    ├─► Consultar SQLite
    │   SELECT * FROM tickets WHERE estado='nuevo'
    │
    └─► Responder JSON
        {tickets: [...], count: 5}
```

### 3. Actualización de Estado

```
Admin (Panel)
    │
    │ PUT /admin/ticket/42/estado
    │ estado=en_proceso&notas_tecnico=...
    ▼
FastAPI Server
    │
    ├─► Verificar JWT
    ├─► UPDATE tickets SET estado='en_proceso' WHERE id=42
    │
    └─► Responder JSON
        {success: true, ticket: {...}}
```

## 🗄️ Modelo de Datos

### Tabla: `tickets`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | INTEGER PK | Identificador único |
| `docente` | VARCHAR(100) | Nombre del docente |
| `curso` | VARCHAR(50) | Curso (ej: 2° A) |
| `aula` | VARCHAR(50) | Aula (ej: Aula 12) |
| `tipo_problema` | VARCHAR(50) | Categoría del problema |
| `descripcion` | TEXT | Descripción detallada |
| `estado` | VARCHAR(20) | nuevo/en_proceso/resuelto/cancelado |
| `creado_en` | DATETIME | Fecha de creación |
| `actualizado_en` | DATETIME | Última actualización |
| `resuelto_en` | DATETIME | Fecha de resolución (nullable) |
| `notas_tecnico` | TEXT | Notas internas del técnico |

### Estados del Ticket

```
┌─────────┐     ┌─────────────┐     ┌──────────┐
│  NUEVO  │────►│ EN PROCESO  │────►│ RESUELTO │
└─────────┘     └─────────────┘     └──────────┘
      │                │
      │                │
      ▼                ▼
┌───────────┐    ┌───────────┐
│ CANCELADO │    │ CANCELADO │
└───────────┘    └───────────┘
```

## 🔐 Seguridad

### Autenticación

```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│   Login     │────────►│   Server    │────────►│   JWT       │
│  (usuario,  │  POST   │  Verifica   │  Genera │  Token      │
│  password)  │         │  con bcrypt │         │  (8 horas)  │
└─────────────┘         └─────────────┘         └─────────────┘
                                                         │
                              ┌──────────────────────────┘
                              │ Cookie HTTPOnly
                              ▼
                        ┌─────────────┐
                        │  Navegador  │
                        │  Almacena   │
                        │  Cookie     │
                        └─────────────┘
```

### Protección de Rutas

| Ruta | Autenticación | Descripción |
|------|---------------|-------------|
| `GET /` | ❌ Público | Formulario docentes |
| `POST /api/tickets` | ❌ Público | Crear ticket |
| `GET /admin` | ✅ JWT | Panel admin |
| `GET /admin/tickets` | ✅ JWT | Listar tickets |
| `PUT /admin/ticket/{id}` | ✅ JWT | Actualizar ticket |

## 🛠️ Stack Tecnológico

### Backend
- **FastAPI**: Framework web asíncrono
- **SQLAlchemy**: ORM para base de datos
- **Pydantic**: Validación de datos
- **python-jose**: Tokens JWT
- **passlib**: Hash de contraseñas

### Base de Datos
- **SQLite**: Base de datos embebida
- No requiere servidor separado
- Archivo único: `soporte.db`

### Frontend
- **Jinja2**: Templates HTML
- **Bootstrap 5**: Framework CSS
- **Bootstrap Icons**: Iconografía
- Vanilla JavaScript (sin frameworks)

### Notificaciones
- **python-telegram-bot**: Bot de Telegram
- **aiosmtplib**: Email asíncrono (opcional)

## 📊 Rendimiento

### Métricas Esperadas

| Métrica | Valor |
|---------|-------|
| Tiempo de respuesta (crear ticket) | < 500ms |
| Tiempo de respuesta (listar tickets) | < 200ms |
| Conexiones simultáneas | > 100 |
| Tickets almacenados | > 10,000 |
| Auto-refresh panel | 30 segundos |

### Optimizaciones

1. **Índices en base de datos**:
   - `estado` (para filtros frecuentes)
   - `creado_en` (para ordenamiento)
   - `curso`, `aula` (para búsquedas)

2. **Notificaciones asíncronas**:
   - No bloquean la respuesta al cliente
   - Telegram se envía en background

3. **Cache de configuración**:
   - `@lru_cache` en `get_settings()`

## 🔧 Escalabilidad

### Opciones de Escalado Futuro

1. **Base de datos**: Migrar a PostgreSQL
   ```python
   # Cambiar en .env
   DATABASE_URL=postgresql://user:pass@localhost/soporte
   ```

2. **Múltiples workers**: Uvicorn con workers
   ```bash
   uvicorn app.main:app --workers 4
   ```

3. **Reverse proxy**: Nginx delante
   ```nginx
   upstream soporte {
       server 127.0.0.1:8000;
   }
   ```

4. **Docker**: Contenerización
   ```dockerfile
   FROM python:3.11-slim
   COPY . /app
   RUN pip install -r requirements.txt
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
   ```

## 📝 Logs

El sistema genera logs en archivo `soporte.log`:

```
2024-01-15 14:30:22 - INFO - Ticket creado: #42 - María Pérez - Aula 12
2024-01-15 14:30:23 - INFO - Notificación Telegram enviada - Ticket #42
2024-01-15 14:35:10 - INFO - Login exitoso: admin
2024-01-15 14:35:15 - INFO - Ticket #42 actualizado a: en_proceso
```

## 🎯 Decisiones de Diseño

### ¿Por qué FastAPI?
- ✅ Rápido y asíncrono
- ✅ Documentación automática (/docs)
- ✅ Validación automática con Pydantic
- ✅ Fácil de aprender y mantener

### ¿Por qué SQLite?
- ✅ Sin configuración de servidor
- ✅ Un solo archivo
- ✅ Suficiente para < 1000 tickets/día
- ✅ Fácil backup (copiar archivo)

### ¿Por qué Telegram?
- ✅ Gratuito
- ✅ Instantáneo
- ✅ Funciona con internet mínima
- ✅ Historial de notificaciones
- ✅ Links directos al panel

### ¿Por qué no WhatsApp?
- ❌ API oficial paga
- ❌ Soluciones no oficiales inestables
- ❌ Términos de servicio restrictivos
