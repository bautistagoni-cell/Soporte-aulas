# Guía de Uso - Sistema de Soporte Técnico

## 👩‍🏫 PARA DOCENTES: Cómo Pedir Soporte

### Acceder al Sistema

1. **Abrir el navegador** (Chrome, Firefox, Edge)
2. **Escribir la dirección**: `http://192.168.1.100:8000`
   - (La IP puede variar, consultar con el técnico)
3. O hacer click en el acceso directo del escritorio: **"Soporte Técnico"**

---

### Enviar un Pedido de Soporte

#### Paso 1: Completar el Formulario

| Campo | Qué escribir | Ejemplo |
|-------|-------------|---------|
| **Nombre** | Tu nombre completo | María Pérez |
| **Curso** | El curso que estás dando | 2° A |
| **Aula** | El número o nombre del aula | Aula 12 |
| **Tipo de Problema** | Seleccionar de la lista | Proyector |
| **Descripción** | Explicar el problema brevemente | "No enciende, parpadea la lámpara" |

#### Paso 2: Usar los Botones Rápidos
- Hay botones grises con cursos y aulas comunes
- Hacer click para completar automáticamente

#### Paso 3: Enviar
- Click en el botón verde **"Enviar Soporte"**
- Esperar la confirmación (aparece un ✓ verde)

#### Paso 4: Listo
- El técnico fue notificado automáticamente
- Aparecerá el número de tu ticket
- Puedes hacer otro pedido o cerrar la ventana

---

### Consejos para Docentes

✅ **Hacer**:
- Ser específico en la descripción
- Indicar si es urgente
- Verificar que el aula sea la correcta
- Guardar el número de ticket

❌ **No hacer**:
- Escribir en MAYÚSCULAS (no es más urgente)
- Enviar múltiples tickets por el mismo problema
- Dejar campos vacíos

---

## 👨‍💻 PARA TÉCNICOS/ADMIN: Panel de Administración

### Acceder al Panel

1. Ir a: `http://192.168.1.100:8000/admin`
2. Ingresar credenciales:
   - **Usuario**: `admin`
   - **Contraseña**: `admin123` (cambiar en producción)

---

### Dashboard Principal

#### Estadísticas en Tiempo Real

| Indicador | Significado |
|-----------|-------------|
| 🔴 **Nuevos** | Tickets sin atender |
| 🟡 **En Proceso** | Tickets que estás atendiendo |
| 🟢 **Resueltos Hoy** | Tickets resueltos hoy |
| 🔵 **Total** | Todos los tickets del sistema |

---

### Gestionar Tickets

#### Filtrar Tickets
Usar los filtros superiores:
- **Estado**: Ver solo nuevos, en proceso, etc.
- **Curso**: Filtrar por curso específico
- **Aula**: Filtrar por aula
- **Fechas**: Ver tickets de un período

#### Acciones Rápidas
En cada ticket hay botones:

| Botón | Acción | Cuándo usar |
|-------|--------|-------------|
| 👁️ | Ver detalle | Para ver toda la información |
| ▶️ | Iniciar | Cuando vas a atender el ticket |
| ✓ | Resolver | Cuando solucionaste el problema |

#### Cambiar Estado de un Ticket

1. Click en el botón **ojo** (ver detalle)
2. Revisar toda la información
3. Agregar notas en el campo "Notas del Técnico" (opcional)
4. Click en el botón correspondiente:
   - **"Iniciar"** → Estado: En Proceso
   - **"Marcar Resuelto"** → Estado: Resuelto
   - **"Reabrir"** → Vuelve a En Proceso

---

### Exportar Datos

1. Aplicar filtros deseados (opcional)
2. Click en el botón **📥 Descargar** (arriba a la derecha)
3. Se descarga un archivo CSV con:
   - Todos los tickets filtrados
   - Fechas, docentes, aulas, problemas
   - Estados y notas

**Usos del CSV**:
- Hacer estadísticas mensuales
- Ver problemas recurrentes
- Reportes a dirección

---

### Auto-Refresh

- El panel se actualiza automáticamente cada **30 segundos**
- Se puede desactivar con el switch "Auto-refresh"
- Muestra cuenta regresiva de segundos

---

## 🔔 Sistema de Notificaciones

### Notificaciones Telegram

Cuando un docente envía un ticket, llega un mensaje:

```
🚨 NUEVO PEDIDO DE SOPORTE 🚨

📽️ Tipo: Proyector
👤 Docente: María Pérez
📚 Curso: 2° A
🏫 Aula: Aula 12
📝 Descripción: No enciende / parpadea la lámpara
🆔 Ticket #: 42
⏰ Hora: 14:35:22

[Ver en panel]
```

### Configurar Notificaciones

Ver **Guía de Instalación** → Paso 4: Configurar Telegram

---

## 📊 Reportes y Estadísticas Útiles

### Problemas Más Frecuentes
Para identificar qué equipos fallan más:
1. Exportar CSV de todos los tickets
2. Abrir en Excel
3. Crear tabla dinámica por "Tipo de Problema"

### Tiempo de Resolución
1. Filtrar tickets "Resueltos"
2. Comparar fecha de creación vs resolución
3. Calcular promedio

### Aulas con Más Problemas
1. Exportar CSV
2. Contar tickets por aula
3. Identificar patrones

---

## 🔐 Seguridad

### Cambiar Contraseña de Admin

1. Generar nuevo hash:
   ```bash
   python -c "from passlib.hash import bcrypt; print(bcrypt.hash('nueva-password'))"
   ```

2. Copiar el hash resultante

3. Pegar en archivo `.env`:
   ```ini
   ADMIN_HASHED_PASSWORD=$2b$12$...
   ```

4. Reiniciar el servidor

### Restringir Acceso por IP (Opcional)

Editar `app/main.py` y agregar:
```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.middleware("http")
async def ip_restriction(request: Request, call_next):
    allowed_ips = ["192.168.1.0/24"]  # Tu red
    # ... lógica de validación
```

---

## 🆘 Solución de Problemas Comunes

### El docente no puede acceder
- Verificar que esté en la misma red WiFi
- Verificar la dirección IP
- Probar con `http://` al principio

### No llegan las notificaciones
- Verificar que el bot de Telegram esté activo
- Revisar TOKEN y CHAT_ID
- Verificar conexión a internet

### El panel no se actualiza
- Refrescar con F5
- Verificar que "Auto-refresh" esté activado
- Revisar conexión de red

### Se olvidó la contraseña de admin
1. Editar archivo `.env`
2. Generar nuevo hash de contraseña
3. Reiniciar servidor

---

## 📞 Contacto y Soporte

Para problemas técnicos avanzados:
- Revisar logs en archivo `soporte.log`
- Consultar documentación técnica
- Contactar al desarrollador

---

## ✅ Checklist Diario para Técnicos

- [ ] Revisar tickets nuevos
- [ ] Atender tickets urgentes primero
- [ ] Actualizar estados de tickets en proceso
- [ ] Marcar tickets resueltos
- [ ] Revisar notificaciones pendientes
