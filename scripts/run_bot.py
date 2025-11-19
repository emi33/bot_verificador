import sys
import os
import logging

# Añade la carpeta superior al path para poder importar 'app'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.__init__ import create_app

# Configura el logging
logger = logging.getLogger(__name__)

def main():
    """Función principal para inicializar y correr el bot."""
    try:
        application = create_app()
        logger.info("Iniciando bot, presiona Ctrl+C para detener...")
        # Usa run_polling para la ejecución local
        application.run_polling() 
    
    # ----------------------------------------------------
    # AÑADIMOS ESTE BLOQUE:
    except KeyboardInterrupt:
        logger.info("Bot detenido manualmente por el usuario (Ctrl+C).")
    # ----------------------------------------------------
    
    except SystemExit as e:
        logger.error(f"El bot no pudo iniciar: {e}")
    except Exception as e:
        logger.critical(f"Error inesperado al ejecutar la aplicación: {e}")

if __name__ == "__main__":
    main()