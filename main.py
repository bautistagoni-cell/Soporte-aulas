"""
Sistema de Soporte Técnico para Colegios
FastAPI Application
"""
import os
import logging
from datetime import datetime, timedelta
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends, Form, HTTPException, status, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.config import get_settings
from app.database import init_db, get_db, Ticket, EstadoTicket, TipoProblema
from app.notifications import notify_new_ticket
from app.auth import (
    crear_token_acceso, 
    verificar_token, 
    verificar_admin,
    TokenData
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("soporte.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    logger.info("🚀 Iniciando Sistema de Soporte Técnico...")
    init_db()
    logger.info(f"📡 Servidor: http://{settings.HOST}:{settings.PORT}")
    yield
    # Shutdown
    logger.info("🛑 Apagando servidor...")


# Crear aplicación FastAPI
app = FastAPI(
    title="Soporte Técnico - Colegio",
    description="Sistema de tickets de soporte técnico para instituciones educativas",
    version="1.0.0",
    lifespan=lifespan
)

# Montar archivos estáticos
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates Jinja2
templates = Jinja2Templates(directory="templates")


# ============================================
# RUTAS PÚBLICAS (Modo Aula)
# ============================================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Página principal - Formulario de nuevo pedido"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "colegio_nombre": settings.COLEGIO_NOMBRE,
        "tipos_problema": [t.value for t in TipoProblema]
    })


@app.post("/api/tickets", response_class=JSONResponse)
async def crear_ticket(
    docente: str = Form(..., min_length=2, max_length=100),
    curso: str = Form(..., min_length=1, max_length=50),
    aula: str = Form(..., min_length=1, max_length=50),
    tipo_problema: str = Form(...),
    descripcion: str = Form(..., min_length=5, max_length=500),
    db: Session = Depends(get_db)
):
    """Crear un nuevo ticket de soporte"""
    try:
        # Sanitizar inputs básicos
        docente = docente.strip().title()
        curso = curso.strip().upper()
        aula = aula.strip().upper()
        descripcion = descripcion.strip()
        
        # Crear ticket en base de datos
        nuevo_ticket = Ticket(
            docente=docente,
            curso=curso,
            aula=aula,
            tipo_problema=tipo_problema,
            descripcion=descripcion,
            estado=EstadoTicket.NUEVO.value,
            creado_en=datetime.now()
        )
        
        db.add(nuevo_ticket)
        db.commit()
        db.refresh(nuevo_ticket)
        
        logger.info(f"✅ Ticket creado: #{nuevo_ticket.id} - {docente} - {aula}")
        
        # Enviar notificación asíncrona
        ticket_data = nuevo_ticket.to_dict()
        notificacion_result = await notify_new_ticket(ticket_data)
        
        return {
            "success": True,
            "message": "Pedido enviado correctamente",
            "ticket_id": nuevo_ticket.id,
            "notificacion": notificacion_result
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error creando ticket: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear el ticket: {str(e)}"
        )


@app.get("/api/tickets/estadisticas")
async def estadisticas_tickets(
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de tickets"""
    try:
        total = db.query(Ticket).count()
        nuevos = db.query(Ticket).filter(Ticket.estado == EstadoTicket.NUEVO.value).count()
        en_proceso = db.query(Ticket).filter(Ticket.estado == EstadoTicket.EN_PROCESO.value).count()
        resueltos_hoy = db.query(Ticket).filter(
            Ticket.estado == EstadoTicket.RESUELTO.value,
            func.date(Ticket.resuelto_en) == func.date("now")
        ).count()
        
        return {
            "total": total,
            "nuevos": nuevos,
            "en_proceso": en_proceso,
            "resueltos_hoy": resueltos_hoy
        }
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return {"error": str(e)}


# ============================================
# RUTAS DE ADMINISTRACIÓN
# ============================================

@app.get("/admin/login", response_class=HTMLResponse)
async def login_page(request: Request, error: Optional[str] = None):
    """Página de login para administradores"""
    return templates.TemplateResponse("login.html", {
        "request": request,
        "colegio_nombre": settings.COLEGIO_NOMBRE,
        "error": error
    })


@app.post("/admin/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    """Procesar login de administrador"""
    if verificar_admin(username, password):
        token = crear_token_acceso({"sub": username, "role": "admin"})
        response = RedirectResponse(url="/admin", status_code=status.HTTP_302_FOUND)
        response.set_cookie(
            key="access_token",
            value=f"Bearer {token}",
            httponly=True,
            max_age=28800  # 8 horas
        )
        logger.info(f"✅ Login exitoso: {username}")
        return response
    else:
        logger.warning(f"❌ Intento de login fallido: {username}")
        return templates.TemplateResponse("login.html", {
            "request": request,
            "colegio_nombre": settings.COLEGIO_NOMBRE,
            "error": "Usuario o contraseña incorrectos"
        })


@app.get("/admin/logout")
async def logout():
    """Cerrar sesión"""
    response = RedirectResponse(url="/admin/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("access_token")
    return response


@app.get("/admin", response_class=HTMLResponse)
async def admin_panel(
    request: Request,
    db: Session = Depends(get_db),
    usuario: TokenData = Depends(verificar_token)
):
    """Panel principal de administración"""
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "colegio_nombre": settings.COLEGIO_NOMBRE,
        "tiempo_refresh": settings.COLEGIO_TIEMPO_REFRESH,
        "usuario": usuario.username
    })


@app.get("/admin/tickets", response_class=JSONResponse)
async def listar_tickets(
    estado: Optional[str] = Query(None),
    curso: Optional[str] = Query(None),
    aula: Optional[str] = Query(None),
    fecha_desde: Optional[str] = Query(None),
    fecha_hasta: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    usuario: TokenData = Depends(verificar_token)
):
    """Listar tickets con filtros opcionales"""
    try:
        query = db.query(Ticket)
        
        # Aplicar filtros
        if estado:
            query = query.filter(Ticket.estado == estado)
        if curso:
            query = query.filter(Ticket.curso.ilike(f"%{curso}%"))
        if aula:
            query = query.filter(Ticket.aula.ilike(f"%{aula}%"))
        if fecha_desde:
            query = query.filter(Ticket.creado_en >= fecha_desde)
        if fecha_hasta:
            query = query.filter(Ticket.creado_en <= fecha_hasta)
        
        # Ordenar por fecha descendente
        tickets = query.order_by(desc(Ticket.creado_en)).limit(limit).all()
        
        return {
            "success": True,
            "count": len(tickets),
            "tickets": [t.to_dict() for t in tickets]
        }
        
    except Exception as e:
        logger.error(f"Error listando tickets: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/admin/ticket/{ticket_id}", response_class=JSONResponse)
async def obtener_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    usuario: TokenData = Depends(verificar_token)
):
    """Obtener detalle de un ticket específico"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket no encontrado"
        )
    return {"success": True, "ticket": ticket.to_dict()}


@app.put("/admin/ticket/{ticket_id}/estado", response_class=JSONResponse)
async def actualizar_estado_ticket(
    ticket_id: int,
    estado: str = Form(...),
    notas_tecnico: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    usuario: TokenData = Depends(verificar_token)
):
    """Actualizar estado de un ticket"""
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket no encontrado"
            )
        
        # Validar estado
        if estado not in [e.value for e in EstadoTicket]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Estado no válido"
            )
        
        ticket.estado = estado
        ticket.actualizado_en = datetime.now()
        
        if notas_tecnico:
            ticket.notas_tecnico = notas_tecnico
        
        # Si se resuelve, guardar fecha de resolución
        if estado == EstadoTicket.RESUELTO.value:
            ticket.resuelto_en = datetime.now()
        
        db.commit()
        db.refresh(ticket)
        
        logger.info(f"✅ Ticket #{ticket_id} actualizado a: {estado}")
        
        return {
            "success": True,
            "message": f"Ticket actualizado a: {estado}",
            "ticket": ticket.to_dict()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error actualizando ticket: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.delete("/admin/ticket/{ticket_id}", response_class=JSONResponse)
async def eliminar_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    usuario: TokenData = Depends(verificar_token)
):
    """Eliminar un ticket (solo admin)"""
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket no encontrado"
            )
        
        db.delete(ticket)
        db.commit()
        
        logger.info(f"✅ Ticket #{ticket_id} eliminado")
        
        return {"success": True, "message": "Ticket eliminado correctamente"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error eliminando ticket: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/admin/exportar/csv")
async def exportar_csv(
    estado: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    usuario: TokenData = Depends(verificar_token)
):
    """Exportar tickets a CSV"""
    import csv
    import io
    
    try:
        query = db.query(Ticket)
        if estado:
            query = query.filter(Ticket.estado == estado)
        
        tickets = query.order_by(desc(Ticket.creado_en)).all()
        
        # Crear CSV en memoria
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Encabezados
        writer.writerow([
            "ID", "Docente", "Curso", "Aula", "Tipo Problema",
            "Descripción", "Estado", "Creado", "Resuelto", "Notas Técnico"
        ])
        
        # Datos
        for t in tickets:
            writer.writerow([
                t.id, t.docente, t.curso, t.aula, t.tipo_problema,
                t.descripcion, t.estado,
                t.creado_en.strftime("%Y-%m-%d %H:%M:%S") if t.creado_en else "",
                t.resuelto_en.strftime("%Y-%m-%d %H:%M:%S") if t.resuelto_en else "",
                t.notas_tecnico or ""
            ])
        
        output.seek(0)
        
        # Guardar temporalmente
        filename = f"tickets_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = f"/tmp/{filename}"
        
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            f.write(output.getvalue())
        
        return FileResponse(
            filepath,
            media_type="text/csv",
            filename=filename
        )
        
    except Exception as e:
        logger.error(f"Error exportando CSV: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# RUTAS DE API PÚBLICA (para integraciones)
# ============================================

@app.get("/api/health")
async def health_check():
    """Endpoint de health check"""
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/api/cursos-aulas")
async def get_cursos_aulas(db: Session = Depends(get_db)):
    """Obtener lista de cursos y aulas existentes (para autocompletado)"""
    cursos = [r[0] for r in db.query(Ticket.curso).distinct().all()]
    aulas = [r[0] for r in db.query(Ticket.aula).distinct().all()]
    
    return {
        "cursos": sorted(list(set(cursos))),
        "aulas": sorted(list(set(aulas)))
    }


# ============================================
# MANEJO DE ERRORES
# ============================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Manejador de excepciones HTTP"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": exc.detail}
        )
    
    # Para rutas web, mostrar página de error
    return templates.TemplateResponse("error.html", {
        "request": request,
        "status_code": exc.status_code,
        "detail": exc.detail
    })


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Manejador de excepciones generales"""
    logger.error(f"Error no manejado: {exc}", exc_info=True)
    
    if request.url.path.startswith("/api/"):
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Error interno del servidor"}
        )
    
    return templates.TemplateResponse("error.html", {
        "request": request,
        "status_code": 500,
        "detail": "Error interno del servidor"
    })
