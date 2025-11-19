from telegram.ext import Application
from .config import TELEGRAM_TOKEN, check_env
from .routes import setup_handlers
from .utils import init_services

def create_app():
    """Crea y configura la instancia de la aplicación de Telegram."""
    if not check_env():
        raise SystemExit("Error de configuración. Revisa el archivo .env.")

    try:
        # Inicializa servicios externos como Gemini
        init_services()
    except RuntimeError as e:
        raise SystemExit(f"Fallo grave en la inicialización: {e}")

    # Crea la aplicación
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Añade los manejadores de la conversación
    handlers = setup_handlers()
    for handler in handlers:
        application.add_handler(handler)

    return application