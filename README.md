🤖 Bot de Factibilidad de ISP (Telegram + Gemini + MongoDB)

Este proyecto implementa un bot de Telegram con arquitectura modular, diseñado para verificar la factibilidad de conexión de internet basada en la ubicación del cliente y reglas de negocio, utilizando Gemini para generar respuestas conversacionales y MongoDB para almacenamiento.

🚀 Despliegue en Railway

El proyecto está estructurado para ser desplegado fácilmente en Railway u otros servicios de hosting que soporten aplicaciones Python.

⚙️ Configuración del Entorno

Clonar el repositorio.

Crear el archivo .env:
Crea un archivo llamado .env en la raíz del proyecto y añade tus credenciales.

# Clave del bot obtenida de BotFather
TELEGRAM_TOKEN="TU_TOKEN_DE_TELEGRAM_AQUI"

# Clave de la API de Gemini (Google AI Studio)
GEMINI_API_KEY="TU_API_KEY_DE_GEMINI_AQUI"

# URI de conexión a tu base de datos MongoDB (Ej: MySQL)
MONGO_URI="mongodb://user:password@host:port/?ssl=true&replicaSet=..."


Instalar dependencias:

pip install -r requirements.txt


▶️ Ejecución

Para iniciar el bot:

python scripts/run_bot.py