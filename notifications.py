"""
Sistema de Notificaciones - Telegram y Email
"""
import asyncio
import logging
from datetime import datetime
from typing import Optional
import platform

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# Flag para verificar si las librerías están disponibles
try:
    from telegram import Bot
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    logger.warning("python-telegram-bot no instalado")

try:
    import aiosmtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False
    logger.warning("aiosmtplib no instalado")


class NotificationManager:
    """Gestor de notificaciones del sistema"""
    
    def __init__(self):
        self.telegram_bot: Optional[Bot] = None
        self._init_telegram()
    
    def _init_telegram(self):
        """Inicializa el bot de Telegram si está configurado"""
        if TELEGRAM_AVAILABLE and settings.TELEGRAM_ENABLED and settings.TELEGRAM_BOT_TOKEN:
            try:
                self.telegram_bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
                logger.info("✅ Bot de Telegram inicializado")
            except Exception as e:
                logger.error(f"❌ Error inicializando Telegram: {e}")
                self.telegram_bot = None
    
    async def send_ticket_notification(self, ticket_data: dict) -> dict:
        """
        Envía notificación de nuevo ticket por todos los canales habilitados
        
        Returns:
            dict con resultados de cada canal
        """
        results = {
            "telegram": False,
            "email": False,
            "errors": []
        }
        
        # Enviar por Telegram
        if settings.TELEGRAM_ENABLED:
            try:
                results["telegram"] = await self._send_telegram(ticket_data)
            except Exception as e:
                results["errors"].append(f"Telegram: {str(e)}")
                logger.error(f"Error enviando Telegram: {e}")
        
        # Enviar por Email
        if settings.EMAIL_ENABLED:
            try:
                results["email"] = await self._send_email(ticket_data)
            except Exception as e:
                results["errors"].append(f"Email: {str(e)}")
                logger.error(f"Error enviando Email: {e}")
        
        # Sonido de notificación (solo Windows)
        if settings.SONIDO_NOTIFICACION and platform.system() == "Windows":
            self._play_notification_sound()
        
        return results
    
    async def _send_telegram(self, ticket: dict) -> bool:
        """Envía notificación por Telegram"""
        if not self.telegram_bot or not settings.TELEGRAM_CHAT_ID:
            logger.warning("Telegram no configurado correctamente")
            return False
        
        # Emoji según tipo de problema
        emojis = {
            "Proyector": "📽️",
            "Audio": "🔊",
            "PC / Computadora": "💻",
            "Internet / Red": "🌐",
            "Impresora": "🖨️",
            "Software": "⚙️",
            "Otro": "🔧"
        }
        emoji = emojis.get(ticket.get("tipo_problema"), "🔧")
        
        # Formatear mensaje
        mensaje = f"""
🚨 <b>NUEVO PEDIDO DE SOPORTE</b> 🚨

{emoji} <b>Tipo:</b> {ticket.get("tipo_problema")}
👤 <b>Docente:</b> {ticket.get("docente")}
📚 <b>Curso:</b> {ticket.get("curso")}
🏫 <b>Aula:</b> {ticket.get("aula")}
📝 <b>Descripción:</b> {ticket.get("descripcion")}
🆔 <b>Ticket #:</b> {ticket.get("id")}
⏰ <b>Hora:</b> {ticket.get("creado_en", datetime.now().strftime("%H:%M:%S"))}

<a href='http://{settings.HOST}:{settings.PORT}/admin/ticket/{ticket.get("id")}'>Ver en panel</a>
        """.strip()
        
        try:
            await self.telegram_bot.send_message(
                chat_id=settings.TELEGRAM_CHAT_ID,
                text=mensaje,
                parse_mode="HTML",
                disable_web_page_preview=True
            )
            logger.info(f"✅ Notificación Telegram enviada - Ticket #{ticket.get('id')}")
            return True
        except Exception as e:
            logger.error(f"❌ Error Telegram: {e}")
            raise
    
    async def _send_email(self, ticket: dict) -> bool:
        """Envía notificación por Email"""
        if not all([
            settings.EMAIL_SMTP_HOST,
            settings.EMAIL_SMTP_USER,
            settings.EMAIL_SMTP_PASSWORD,
            settings.EMAIL_TO
        ]):
            logger.warning("Email no configurado correctamente")
            return False
        
        # Crear mensaje
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🚨 Nuevo Ticket de Soporte #{ticket.get('id')} - {ticket.get('aula')}"
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = settings.EMAIL_TO
        
        # Versión HTML
        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2 style="color: #dc3545;">🚨 Nuevo Pedido de Soporte Técnico</h2>
            <table style="border-collapse: collapse; width: 100%; max-width: 600px;">
                <tr style="background: #f8f9fa;">
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Ticket #</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('id')}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Tipo de Problema</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('tipo_problema')}</td>
                </tr>
                <tr style="background: #f8f9fa;">
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Docente</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('docente')}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Curso</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('curso')}</td>
                </tr>
                <tr style="background: #f8f9fa;">
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Aula</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('aula')}</td>
                </tr>
                <tr>
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Descripción</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('descripcion')}</td>
                </tr>
                <tr style="background: #f8f9fa;">
                    <td style="padding: 10px; border: 1px solid #dee2e6;"><b>Hora</b></td>
                    <td style="padding: 10px; border: 1px solid #dee2e6;">{ticket.get('creado_en')}</td>
                </tr>
            </table>
            <p style="margin-top: 20px;">
                <a href="http://{settings.HOST}:{settings.PORT}/admin" 
                   style="background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                    Ver Panel de Administración
                </a>
            </p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html, "html"))
        
        try:
            await aiosmtplib.send(
                msg,
                hostname=settings.EMAIL_SMTP_HOST,
                port=settings.EMAIL_SMTP_PORT,
                username=settings.EMAIL_SMTP_USER,
                password=settings.EMAIL_SMTP_PASSWORD,
                start_tls=True
            )
            logger.info(f"✅ Email enviado - Ticket #{ticket.get('id')}")
            return True
        except Exception as e:
            logger.error(f"❌ Error Email: {e}")
            raise
    
    def _play_notification_sound(self):
        """Reproduce sonido de notificación (Windows)"""
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            pass  # Silenciosamente fallar si no está disponible


# Instancia global del gestor de notificaciones
notification_manager = NotificationManager()


async def notify_new_ticket(ticket_data: dict) -> dict:
    """Función helper para enviar notificación de nuevo ticket"""
    return await notification_manager.send_ticket_notification(ticket_data)
