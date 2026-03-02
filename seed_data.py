"""
Script para poblar la base de datos con datos de ejemplo
Útil para pruebas y demostraciones
"""
import os
import sys
from datetime import datetime, timedelta
import random

# Asegurar que estamos en el directorio correcto
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Configurar entorno
from app.config import get_settings
from app.database import init_db, SessionLocal, Ticket, EstadoTicket, TipoProblema

settings = get_settings()

# Datos de ejemplo
DOCENTES = [
    "María Pérez", "Juan García", "Ana López", "Carlos Rodríguez",
    "Laura Martínez", "Pedro Sánchez", "Carmen Fernández", "Miguel González",
    "Isabel Ruiz", "Francisco Moreno", "Dolores Jiménez", "Antonio Álvarez"
]

CURSOS = ["1° A", "1° B", "2° A", "2° B", "3° A", "3° B", "4° A", "4° B", "5° A", "5° B"]

AULAS = ["Aula 1", "Aula 2", "Aula 3", "Aula 4", "Aula 5", "Aula 6", 
         "Aula 7", "Aula 8", "Aula 9", "Aula 10", "Laboratorio", "Biblioteca", "SUM"]

TIPOS_PROBLEMA = ["Proyector", "Audio", "PC / Computadora", "Internet / Red", "Impresora", "Software", "Otro"]

DESCRIPCIONES = {
    "Proyector": [
        "No enciende, parpadea la lámpara",
        "Imagen borrosa, no enfoca",
        "No detecta la computadora",
        "Se apaga solo después de unos minutos",
        "Colores distorsionados",
        "Ruido extraño en el ventilador"
    ],
    "Audio": [
        "No se escucha nada",
        "Volumen muy bajo",
        "Ruido de fondo constante",
        "Un solo parlante funciona",
        "Se corta intermitentemente"
    ],
    "PC / Computadora": [
        "No enciende",
        "Muy lenta para iniciar",
        "Pantalla azul",
        "No reconoce el teclado",
        "Mouse no responde",
        "Se reinicia sola"
    ],
    "Internet / Red": [
        "Sin conexión a internet",
        "Muy lenta la navegación",
        "No accede a sitios educativos",
        "Se desconecta constantemente",
        "No aparece la red WiFi"
    ],
    "Impresora": [
        "No imprime",
        "Atascó el papel",
        "Tinta baja",
        "No detecta la impresora",
        "Imprime con rayas"
    ],
    "Software": [
        "No abre el programa",
        "Error al guardar archivos",
        "Se cierra inesperadamente",
        "Licencia vencida",
        "No permite iniciar sesión"
    ],
    "Otro": [
        "Problema con el aire acondicionado",
        "Luz del aula no funciona",
        "Silla rota",
        "Pizarrón dañado",
        "Problema con la cerradura"
    ]
}


def crear_ticket_ejemplo(db, dias_atras=0, estado=None):
    """Crea un ticket de ejemplo"""
    tipo = random.choice(TIPOS_PROBLEMA)
    
    # Fecha aleatoria en el rango especificado
    fecha = datetime.now() - timedelta(
        days=dias_atras,
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59)
    )
    
    # Determinar estado
    if estado is None:
        pesos_estados = [0.3, 0.3, 0.3, 0.1]  # nuevo, en_proceso, resuelto, cancelado
        estado = random.choices(
            [EstadoTicket.NUEVO.value, EstadoTicket.EN_PROCESO.value, 
             EstadoTicket.RESUELTO.value, EstadoTicket.CANCELADO.value],
            weights=pesos_estados
        )[0]
    
    ticket = Ticket(
        docente=random.choice(DOCENTES),
        curso=random.choice(CURSOS),
        aula=random.choice(AULAS),
        tipo_problema=tipo,
        descripcion=random.choice(DESCRIPCIONES[tipo]),
        estado=estado,
        creado_en=fecha,
        actualizado_en=fecha,
        resuelto_en=fecha if estado == EstadoTicket.RESUELTO.value else None,
        notas_tecnico="Resuelto." if estado == EstadoTicket.RESUELTO.value else None
    )
    
    db.add(ticket)
    return ticket


def poblar_base_datos(cantidad=30):
    """Poblar la base de datos con datos de ejemplo"""
    print("🚀 Iniciando base de datos...")
    init_db()
    
    db = SessionLocal()
    
    try:
        print(f"📝 Creando {cantidad} tickets de ejemplo...")
        
        # Crear tickets distribuidos en el tiempo
        for i in range(cantidad):
            # Distribuir tickets en los últimos 30 días
            dias_atras = random.randint(0, 30)
            crear_ticket_ejemplo(db, dias_atras=dias_atras)
            
            if (i + 1) % 10 == 0:
                print(f"   ✓ Creados {i + 1} tickets...")
        
        db.commit()
        print(f"✅ {cantidad} tickets creados exitosamente!")
        
        # Mostrar estadísticas
        from sqlalchemy import func
        
        total = db.query(Ticket).count()
        nuevos = db.query(Ticket).filter(Ticket.estado == EstadoTicket.NUEVO.value).count()
        en_proceso = db.query(Ticket).filter(Ticket.estado == EstadoTicket.EN_PROCESO.value).count()
        resueltos = db.query(Ticket).filter(Ticket.estado == EstadoTicket.RESUELTO.value).count()
        cancelados = db.query(Ticket).filter(Ticket.estado == EstadoTicket.CANCELADO.value).count()
        
        print("\n📊 Estadísticas:")
        print(f"   Total: {total}")
        print(f"   Nuevos: {nuevos}")
        print(f"   En Proceso: {en_proceso}")
        print(f"   Resueltos: {resueltos}")
        print(f"   Cancelados: {cancelados}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        db.close()


def limpiar_base_datos():
    """Elimina todos los datos de la base de datos"""
    db = SessionLocal()
    try:
        print("🗑️  Eliminando todos los tickets...")
        db.query(Ticket).delete()
        db.commit()
        print("✅ Base de datos limpiada")
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Poblar base de datos con datos de ejemplo")
    parser.add_argument("--cantidad", type=int, default=30, help="Cantidad de tickets a crear (default: 30)")
    parser.add_argument("--limpiar", action="store_true", help="Limpiar base de datos antes de poblar")
    parser.add_argument("--solo-limpiar", action="store_true", help="Solo limpiar, no crear datos")
    
    args = parser.parse_args()
    
    if args.solo_limpiar:
        limpiar_base_datos()
    else:
        if args.limpiar:
            limpiar_base_datos()
        poblar_base_datos(args.cantidad)
    
    print("\n✨ Listo! Puedes iniciar el servidor con: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000")
