"""
Configuración de Base de Datos y Modelos
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import enum
from app.config import get_settings

settings = get_settings()

# Crear engine de SQLite
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class EstadoTicket(str, enum.Enum):
    """Estados posibles de un ticket"""
    NUEVO = "nuevo"
    EN_PROCESO = "en_proceso"
    RESUELTO = "resuelto"
    CANCELADO = "cancelado"


class TipoProblema(str, enum.Enum):
    """Tipos de problemas predefinidos"""
    PROYECTOR = "Proyector"
    AUDIO = "Audio"
    PC = "PC / Computadora"
    INTERNET = "Internet / Red"
    IMPRESORA = "Impresora"
    SOFTWARE = "Software"
    OTRO = "Otro"


class Ticket(Base):
    """Modelo de Ticket de Soporte"""
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    docente = Column(String(100), nullable=False, index=True)
    curso = Column(String(50), nullable=False, index=True)
    aula = Column(String(50), nullable=False, index=True)
    tipo_problema = Column(String(50), nullable=False)
    descripcion = Column(Text, nullable=False)
    estado = Column(String(20), default=EstadoTicket.NUEVO.value, index=True)
    
    # Timestamps
    creado_en = Column(DateTime, default=datetime.now, index=True)
    actualizado_en = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    resuelto_en = Column(DateTime, nullable=True)
    
    # Notas del técnico
    notas_tecnico = Column(Text, nullable=True)
    
    def to_dict(self):
        """Convierte el ticket a diccionario"""
        return {
            "id": self.id,
            "docente": self.docente,
            "curso": self.curso,
            "aula": self.aula,
            "tipo_problema": self.tipo_problema,
            "descripcion": self.descripcion,
            "estado": self.estado,
            "creado_en": self.creado_en.isoformat() if self.creado_en else None,
            "actualizado_en": self.actualizado_en.isoformat() if self.actualizado_en else None,
            "resuelto_en": self.resuelto_en.isoformat() if self.resuelto_en else None,
            "notas_tecnico": self.notas_tecnico,
        }
    
    def __repr__(self):
        return f"<Ticket {self.id}: {self.docente} - {self.aula} - {self.estado}>"


def init_db():
    """Inicializa la base de datos creando todas las tablas"""
    Base.metadata.create_all(bind=engine)
    print("✅ Base de datos inicializada correctamente")


def get_db():
    """Generador de sesiones de base de datos"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
