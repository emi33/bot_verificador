import os
import logging
from dotenv import load_dotenv

# Carga las variables de entorno (.env)
load_dotenv()

# --- Variables de Entorno ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# --- Variables de MySQL ---
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "12345")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "bot_telegram_contratos")

# --- Constantes del Bot ---
GET_DNI, GET_LOCATION, GET_DOMICILIO, CONFIRM_DOMICILIO, EDIT_DOMICILIO, CONFIRM_RESERVA = range(6)


# --- Configuración de Logging ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

def check_env():
    """Verifica que las variables críticas estén cargadas."""
    if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
        logger.error("Faltan variables de entorno críticas (TELEGRAM_TOKEN, GEMINI_API_KEY).")
        return False
    return True