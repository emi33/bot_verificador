import logging
import pymysql
import google.generativeai as genai
from .config import GEMINI_API_KEY, logger, MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE

# Inicialización global de Gemini
gemini_model = None

def init_services():
    """Inicializa los servicios externos como Gemini."""
    global gemini_model

    # 1. Configura la API de Gemini
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        gemini_model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("Modelo de Gemini cargado exitosamente.")
    except Exception as e:
        logger.error(f"Error al configurar Gemini: {e}")
        raise RuntimeError("Fallo al inicializar Gemini.")

def get_gemini_model():
    """Devuelve la instancia del modelo Gemini."""
    if gemini_model is None:
        init_services()
    return gemini_model

def get_mysql_connection():
    """Crea y devuelve una nueva conexión a MySQL."""
    try:
        return pymysql.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False # Importante para manejar transacciones manualmente
        )
    except Exception as e:
        logger.error(f"Error al crear una nueva conexión a MySQL: {e}")
        raise

def get_collections():
    """Devuelve las colecciones (función placeholder para compatibilidad futura)."""
    return {()}