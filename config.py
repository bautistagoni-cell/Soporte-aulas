"""
Configuración del Sistema de Soporte Técnico
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class Settings(BaseSettings):
    """Configuración cargada desde variables de entorno"""
    
    # Servidor
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # Base de datos
    DATABASE_URL: str = "sqlite:///./soporte.db"
    
    # Seguridad
    SECRET_KEY: str = "cambia-esto-en-produccion"
    ADMIN_USERNAME: str = "admin"
    ADMIN_HASHED_PASSWORD: str = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"
    
    # Telegram
    TELEGRAM_ENABLED: bool = False
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    
    # Email
    EMAIL_ENABLED: bool = False
    EMAIL_SMTP_HOST: str = ""
    EMAIL_SMTP_PORT: int = 587
    EMAIL_SMTP_USER: str = ""
    EMAIL_SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = ""
    EMAIL_TO: str = ""
    
    # Colegio
    COLEGIO_NOMBRE: str = "Institución Educativa"
    COLEGIO_TIEMPO_REFRESH: int = 30
    
    # Sonido
    SONIDO_NOTIFICACION: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def verify_admin_password(self, plain_password: str) -> bool:
        """Verifica la contraseña del admin"""
        return pwd_context.verify(plain_password, self.ADMIN_HASHED_PASSWORD)
    
    def hash_password(self, password: str) -> str:
        """Genera hash de contraseña"""
        return pwd_context.hash(password)


@lru_cache()
def get_settings() -> Settings:
    """Retorna instancia cacheada de configuración"""
    return Settings()
