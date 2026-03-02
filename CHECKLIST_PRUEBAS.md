# Checklist de Pruebas - Sistema de Soporte Técnico

## 🧪 Pruebas Funcionales

### 1. Acceso y Navegación

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 1.1 | Página principal carga | Abrir `http://IP:8000/` | Formulario visible | ☐ |
| 1.2 | Login admin carga | Ir a `/admin/login` | Formulario de login | ☐ |
| 1.3 | Panel admin protegido | Ir a `/admin` sin login | Redirige a login | ☐ |
| 1.4 | Logout funciona | Click en "Salir" | Cierra sesión | ☐ |

### 2. Creación de Tickets (Docente)

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 2.1 | Crear ticket válido | Completar formulario y enviar | Mensaje de éxito, número de ticket | ☐ |
| 2.2 | Validación nombre vacío | Dejar nombre vacío | No envía, muestra error | ☐ |
| 2.3 | Validación descripción corta | Escribir "hola" | No envía (mínimo 5 caracteres) | ☐ |
| 2.4 | Botones rápidos de curso | Click en "2° A" | Completa campo curso | ☐ |
| 2.5 | Botones rápidos de aula | Click en "Aula 5" | Completa campo aula | ☐ |
| 2.6 | Contador de caracteres | Escribir en descripción | Muestra contador actualizado | ☐ |
| 2.7 | Guardar nombre docente | Enviar ticket, recargar | Nombre precargado | ☐ |
| 2.8 | Modal de éxito | Crear ticket | Aparece modal con número | ☐ |
| 2.9 | Nuevo pedido después | Click "Nuevo Pedido" | Formulario limpio | ☐ |

### 3. Notificaciones

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 3.1 | Notificación Telegram | Crear ticket | Llega mensaje a Telegram | ☐ |
| 3.2 | Contenido Telegram | Revisar mensaje | Tiene todos los datos | ☐ |
| 3.3 | Link en Telegram | Click en "Ver en panel" | Abre panel admin | ☐ |
| 3.4 | Notificación Email (si aplica) | Crear ticket | Llega email | ☐ |

### 4. Panel de Administración

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 4.1 | Login correcto | User: admin, Pass: admin123 | Accede al panel | ☐ |
| 4.2 | Login incorrecto | User: admin, Pass: wrong | Muestra error | ☐ |
| 4.3 | Ver tickets | Entrar al panel | Lista de tickets visible | ☐ |
| 4.4 | Estadísticas | Revisar tarjetas superiores | Números actualizados | ☐ |
| 4.5 | Filtro por estado | Seleccionar "Nuevos" | Muestra solo nuevos | ☐ |
| 4.6 | Filtro por curso | Escribir "2° A" | Filtra correctamente | ☐ |
| 4.7 | Filtro por aula | Escribir "Aula 12" | Filtra correctamente | ☐ |
| 4.8 | Filtro por fecha | Seleccionar rango | Filtra correctamente | ☐ |
| 4.9 | Ver detalle ticket | Click en 👁️ | Abre modal con info | ☐ |
| 4.10 | Cambiar a "En Proceso" | Click en ▶️ | Estado cambia, color amarillo | ☐ |
| 4.11 | Cambiar a "Resuelto" | Click en ✓ | Estado cambia, color verde | ☐ |
| 4.12 | Agregar notas | Escribir notas y cambiar estado | Notas guardadas | ☐ |
| 4.13 | Exportar CSV | Click en 📥 | Descarga archivo CSV | ☐ |
| 4.14 | Auto-refresh | Esperar 30 segundos | Se actualiza lista | ☐ |
| 4.15 | Desactivar auto-refresh | Desmarcar switch | Deja de actualizar | ☐ |

### 5. Base de Datos

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 5.1 | Persistencia | Crear ticket, reiniciar servidor | Ticket sigue existiendo | ☐ |
| 5.2 | Estados persistentes | Cambiar estado, recargar | Estado guardado | ☐ |
| 5.3 | Notas persistentes | Agregar notas, recargar | Notas guardadas | ☐ |

---

## 🔒 Pruebas de Seguridad

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 6.1 | SQL Injection | Escribir `' OR '1'='1` en campos | No afecta, datos sanitizados | ☐ |
| 6.2 | XSS | Escribir `<script>alert('xss')</script>` | Script no se ejecuta | ☐ |
| 6.3 | Acceso sin token | Llamar API `/admin/tickets` sin login | Error 401 | ☐ |
| 6.4 | Token expirado | Esperar 8 horas, intentar acceder | Redirige a login | ☐ |
| 6.5 | Contraseña hasheada | Ver archivo .env | Password no está en texto plano | ☐ |

---

## 🌐 Pruebas de Red

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 7.1 | Acceso desde servidor | Abrir `localhost:8000` | Funciona | ☐ |
| 7.2 | Acceso desde otra PC | Desde otra PC abrir `http://IP:8000` | Funciona | ☐ |
| 7.3 | Acceso desde celular | Desde celular en WiFi | Funciona | ☐ |
| 7.4 | Puerto firewall | Verificar puerto 8000 | Está abierto | ☐ |
| 7.5 | IP fija | Reiniciar servidor | Mantiene misma IP | ☐ |

---

## 📱 Pruebas de Usabilidad

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 8.1 | Responsive móvil | Abrir en celular | Se ve bien, usable | ☐ |
| 8.2 | Tiempo de carga | Medir carga página | Menos de 3 segundos | ☐ |
| 8.3 | Tiempo de envío | Crear ticket | Menos de 20 segundos | ☐ |
| 8.4 | Sin JavaScript | Desactivar JS | Formulario básico funciona | ☐ |
| 8.5 | Navegadores | Probar Chrome, Firefox, Edge | Funciona en todos | ☐ |

---

## 🔄 Pruebas de Carga (Opcional)

| # | Prueba | Pasos | Resultado Esperado | ✓ |
|---|--------|-------|-------------------|---|
| 9.1 | 10 tickets simultáneos | Crear 10 tickets rápido | Todos se procesan | ☐ |
| 9.2 | 100 tickets en DB | Crear 100 tickets | Panel sigue rápido | ☐ |
| 9.3 | Múltiples usuarios | 5 personas usando a la vez | Sin problemas | ☐ |

---

## 📝 Registro de Pruebas

**Fecha de pruebas**: ___________

**Probado por**: ___________

**Versión del sistema**: ___________

**Resultado general**:
- ☐ TODAS LAS PRUEBAS PASARON
- ☐ ALGUNAS PRUEBAS FALLARON (ver detalle abajo)

**Problemas encontrados**:

| # | Prueba | Descripción del problema | Severidad |
|---|--------|-------------------------|-----------|
| 1 | | | ☐ Alta ☐ Media ☐ Baja |
| 2 | | | ☐ Alta ☐ Media ☐ Baja |
| 3 | | | ☐ Alta ☐ Media ☐ Baja |

**Acciones correctivas**:

---

## ✅ Sign-off

| Rol | Nombre | Firma | Fecha |
|-----|--------|-------|-------|
| Técnico responsable | | | |
| Director/Coordinador | | | |

---

## 🚀 Pre-Deploy Checklist

Antes de poner en producción:

- [ ] Todas las pruebas críticas pasaron (1-5)
- [ ] Configuración .env correcta
- [ ] Contraseña de admin cambiada
- [ ] Telegram configurado y probado
- [ ] IP fija configurada
- [ ] Firewall configurado
- [ ] Servicio de Windows creado
- [ ] Accesos directos creados en PCs
- [ ] Backup de base de datos configurado
- [ ] Guía de uso impresa para docentes
- [ ] Capacitación a docentes realizada
