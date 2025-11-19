from telegram.ext import CommandHandler, MessageHandler, filters, ConversationHandler
from .config import GET_DNI, GET_LOCATION, GET_DOMICILIO, CONFIRM_DOMICILIO, EDIT_DOMICILIO, CONFIRM_RESERVA
from .handlers import start, get_dni, get_location, get_domicilio, proceed_with_reservation, edit_domicilio_menu, ask_for_edit, handle_edit, back_to_summary, confirm_reserva, no_reservar, cancel

def setup_handlers():
    """Define y retorna todos los handlers de la aplicación."""
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            GET_DNI: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_dni)
            ],
            GET_LOCATION: [
                MessageHandler(filters.LOCATION, get_location)
            ],
            GET_DOMICILIO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_domicilio)
            ],
            CONFIRM_DOMICILIO: [
                MessageHandler(filters.Regex("^✅ Confirmar$"), proceed_with_reservation),
                MessageHandler(filters.Regex("^✏️ Editar$"), edit_domicilio_menu),
                MessageHandler(filters.Regex("^❌ Cancelar$"), cancel),
            ],
            EDIT_DOMICILIO: [
                MessageHandler(filters.Regex("^(Tipo Domicilio|Calle|Número)$"), ask_for_edit),
                MessageHandler(filters.Regex("^↩️ Volver$"), back_to_summary),
                # Este handler debe ir al final para capturar el texto libre del usuario
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_edit),
            ],
            CONFIRM_RESERVA: [
            MessageHandler(filters.Regex("^Sí$"), confirm_reserva),
            MessageHandler(filters.Regex("^No$"), no_reservar),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    return [conv_handler]
