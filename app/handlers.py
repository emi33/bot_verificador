from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler

from app.gemini_utils import interpretar_domicilio, generar_resumen_domicilio_ia
from .config import GET_DNI, GET_LOCATION, GET_DOMICILIO, CONFIRM_DOMICILIO, EDIT_DOMICILIO, CONFIRM_RESERVA, logger
from .validations import validar_dni, validar_descripcion_domicilio
from .utils import get_gemini_model
from . import services

gemini_model = get_gemini_model()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia la conversación y pide el DNI."""
    await update.message.reply_text(
        "¡Hola! Soy tu asistente de factibilidad.\n\n"
        "Por favor, indicame tu *DNI* para verificar tu estado de cliente.",
        parse_mode="Markdown"
    )
    return GET_DNI


async def get_dni(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Consulta la base y pide ubicación."""
    dni_ingresado = update.message.text.strip()

    error_dni = validar_dni(dni_ingresado)
    if error_dni:
        await update.message.reply_text(error_dni)
        return GET_DNI

    context.user_data['dni'] = dni_ingresado
    logger.info(f"DNI recibido: {dni_ingresado}")

    cliente = services.buscar_cliente_por_dni(dni_ingresado)

    if cliente:
        nombre = cliente["nombre"]
        # Si el cliente existe en la tabla cliente_deudor, se considera deudor.
        estado_cliente = "deudor"
        logger.info('🔴 Cliente encontrado: *{nombre}*.')
        mensaje_estado = f"🔴 Cliente validado exitosamente. Puedes continuar..."
    else:
        nombre = "Cliente Nuevo"
        estado_cliente = "nuevo"
        mensaje_estado = "⚪ No encontré registros previos. Se continuará con la verificación de factibilidad."

    context.user_data.update({
        "nombre": nombre,
        "estado_cliente": estado_cliente
    })

    await update.message.reply_text(mensaje_estado, parse_mode="Markdown")

    location_button = KeyboardButton(text="📍 Enviar mi Ubicación", request_location=True)
    reply_markup = ReplyKeyboardMarkup([[location_button]], resize_keyboard=True, one_time_keyboard=True)

    await update.message.reply_text(
        "\nAhora enviá tu ubicación para continuar con la verificación de factibilidad:",
        reply_markup=reply_markup
    )

    return GET_LOCATION


async def get_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_location = update.message.location
    context.user_data['lat'] = user_location.latitude
    context.user_data['lon'] = user_location.longitude
    logger.info(f"Ubicación recibida: lat={user_location.latitude}, lon={user_location.longitude}")

    await update.message.reply_text(
        "Perfecto, ubicación recibida 📍.\n\n"
        "Ahora, por favor describí brevemente el tipo de domicilio donde se instalaría el servicio.\n\n"
        "Ejemplo: 'Vivo en una casa particular', 'Es un edificio con varios departamentos', "
        "'Es un colegio', 'Barrio privado con calles internas', etc."
    )
    return GET_DOMICILIO


async def get_domicilio(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    texto_original = update.message.text.strip()
    
    error_descripcion = validar_descripcion_domicilio(texto_original)
    if error_descripcion:
        await update.message.reply_text(error_descripcion)
        return GET_DOMICILIO

    domicilio_parcial = context.user_data.get("domicilio_parcial", {})
    
    partes_previas = []
    if domicilio_parcial.get("tipo_domicilio") and domicilio_parcial.get("tipo_domicilio") != "desconocido": partes_previas.append(f"tipo: {domicilio_parcial['tipo_domicilio']}")
    if domicilio_parcial.get("calle"): partes_previas.append(f"calle: {domicilio_parcial['calle']}")
    if domicilio_parcial.get("numero"): partes_previas.append(f"número: {domicilio_parcial['numero']}")
    
    texto_previo = ", ".join(partes_previas)

    texto_a_analizar = f"Los datos previos son: [{texto_previo}]. La nueva información que agrega o corrige el usuario es: '{texto_original}'" if texto_previo else texto_original

    logger.info(f"Analizando domicilio con Gemini: '{texto_a_analizar}'")
    data = interpretar_domicilio(texto_a_analizar, gemini_model, logger)
    logger.info(f"Domicilio interpretado: {data}")

    tipo_domicilio = data.get("tipo_domicilio", "desconocido")
    calle = data.get("calle", None)
    numero = data.get("numero", None)

    if numero is not None and numero != 's/n':
        try:
            if int(numero) > 99999:
                await update.message.reply_text("El número de la dirección no puede tener más de 5 dígitos. Por favor, ingresa la dirección nuevamente.")
                return GET_DOMICILIO
        except (ValueError, TypeError):
            pass

    if tipo_domicilio and tipo_domicilio != "desconocido":
        domicilio_parcial["tipo_domicilio"] = tipo_domicilio
    if calle:
        domicilio_parcial["calle"] = calle
    if numero:
        domicilio_parcial["numero"] = numero

    mensajes_faltantes = []
    if not domicilio_parcial.get("tipo_domicilio") or domicilio_parcial.get("tipo_domicilio") == "desconocido":
        mensajes_faltantes.append("el tipo de domicilio (casa, departamento, etc.)")
    if not domicilio_parcial.get("calle"):
        mensajes_faltantes.append("el nombre de la calle")
    if not domicilio_parcial.get("numero"):
        mensajes_faltantes.append("la altura de la calle")

    if mensajes_faltantes:
        context.user_data["domicilio_parcial"] = domicilio_parcial
        logger.info(f"Guardando domicilio parcial en contexto: {context.user_data['domicilio_parcial']}")

        mensaje_base = "¡Casi lo tenemos! "
        if domicilio_parcial.get("tipo_domicilio") and domicilio_parcial.get("tipo_domicilio") != "desconocido":
            mensaje_base = f"Perfecto, entiendo que es un/a *{domicilio_parcial['tipo_domicilio']}*. "
        
        partes_faltantes = " y ".join(mensajes_faltantes)
        mensaje_final = f"{mensaje_base}Pero para continuar, necesito que me indiques {partes_faltantes}."
        
        logger.warning(f"Faltan datos en la descripción: {partes_faltantes}. Pidiendo al usuario que reintente.")
        await update.message.reply_text(mensaje_final, parse_mode="Markdown")
        return GET_DOMICILIO

    context.user_data["domicilio_completo"] = domicilio_parcial
    context.user_data.pop("domicilio_parcial", None)

    return await show_summary_and_confirm(update, context)


async def show_summary_and_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Muestra el resumen del domicilio y pide confirmación."""
    domicilio_completo = context.user_data.get("domicilio_completo")
    logger.info(f"Mostrando resumen para confirmación: {domicilio_completo}")

    resumen = generar_resumen_domicilio_ia(domicilio_completo, logger=logger)

    reply_markup = ReplyKeyboardMarkup(
        [["✅ Confirmar", "✏️ Editar"], ["❌ Cancelar"]],
        one_time_keyboard=True,
        resize_keyboard=True
    )

    await update.message.reply_text(
        text=resumen,
        parse_mode="Markdown",
        reply_markup=reply_markup
    )
    logger.info("Resumen mostrado al usuario, esperando confirmación.")
    return CONFIRM_DOMICILIO


async def proceed_with_reservation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """El usuario confirmó. Procede a guardar en BBDD y buscar NAP."""
    logger.info("Usuario confirmó el domicilio. Procediendo con la reserva.")
    await update.message.reply_text("¡Perfecto! Procesando tu solicitud...", reply_markup=ReplyKeyboardRemove())

    # Recopilar todos los datos necesarios para la solicitud
    solicitud_data = {
        "domicilio_completo": context.user_data.get("domicilio_completo"),
        "tipo_domicilio": context.user_data.get("domicilio_completo", {}).get("tipo_domicilio"),
        "calle": context.user_data.get("domicilio_completo", {}).get("calle"),
        "numero": context.user_data.get("domicilio_completo", {}).get("numero"),
        "dni": context.user_data.get("dni"),
        "lat": context.user_data.get("lat"),
        "lon": context.user_data.get("lon"),
    }

    solicitud_id = services.crear_solicitud(solicitud_data)

    if not solicitud_id:
        await update.message.reply_text("⚠️ Error al guardar el domicilio en la base de datos.")
        context.user_data.clear()
        return ConversationHandler.END

    context.user_data["solicitud_id"] = solicitud_id

    # Delegamos la lógica de negocio de factibilidad al servicio
    resultado_factibilidad, nap_cercana = services.procesar_factibilidad(
        solicitud_id, solicitud_data['lat'], solicitud_data['lon']
    )

    # El handler solo se encarga de la respuesta al usuario
    if resultado_factibilidad == 'SIN_COBERTURA':
        await update.message.reply_text(
            "Hemos procesado tu solicitud y actualmente no hay cobertura en tu ubicación exacta. \n\n"
            "Guardaremos tus datos y nuestro equipo técnico revisará la posibilidad de expandir el servicio a tu zona.\n\n"
            "¡Gracias por tu interés!",
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data.clear()
        return ConversationHandler.END

    if resultado_factibilidad == 'LISTA_DE_ESPERA':
        await update.message.reply_text(
            "🔴 Lo sentimos, en este momento todos los cupos en tu zona están ocupados debido a la alta demanda.\n\n"
            "¡No te preocupes! Hemos guardado tu solicitud y te hemos añadido a nuestra lista de espera. "
            "Nos pondremos en contacto contigo tan pronto como se libere un lugar.\n\n"
            "Agradecemos mucho tu interés y paciencia. 🙏",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data.clear()
        return ConversationHandler.END

    if resultado_factibilidad == 'FACTIBLE':
        context.user_data["nap_cercana"] = nap_cercana
        mensaje = (
            "¡Excelentes noticias! ✅\n\n"
            "Hemos confirmado que hay cupos disponibles para instalar internet en tu domicilio.\n\n"
            "Si confirmas, **reservaremos un puerto para ti**.\n\n"
            "¿Deseas continuar y reservar tu lugar?"
        )
        reply_markup = ReplyKeyboardMarkup([["Sí", "No"]], one_time_keyboard=True, resize_keyboard=True)

        await update.message.reply_text(text=mensaje, parse_mode="Markdown", reply_markup=reply_markup)
        return CONFIRM_RESERVA

    # Fallback por si ocurre un estado no manejado
    logger.error(f"Resultado de factibilidad no manejado: {resultado_factibilidad}")
    await update.message.reply_text(
        "⚠️ Ocurrió un error inesperado al verificar la disponibilidad. Por favor, intenta de nuevo más tarde.",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END


async def edit_domicilio_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Muestra el menú de edición de domicilio."""
    logger.info("Usuario solicitó editar el domicilio.")
    reply_markup = ReplyKeyboardMarkup(
        [["Tipo Domicilio", "Calle", "Número"], ["↩️ Volver"]],
        resize_keyboard=True
    )
    await update.message.reply_text("¿Qué dato te gustaría editar?", reply_markup=reply_markup)
    return EDIT_DOMICILIO


async def ask_for_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pide al usuario el nuevo valor para el campo a editar."""
    campo_a_editar = update.message.text.lower()
    if "tipo" in campo_a_editar:
        context.user_data["campo_editando"] = "tipo_domicilio"
        mensaje = "Entendido, por favor, indica el nuevo tipo de domicilio (ej: casa, departamento)."
    elif "calle" in campo_a_editar:
        context.user_data["campo_editando"] = "calle"
        mensaje = "Entendido, por favor, indica el nuevo nombre de la calle."
    elif "número" in campo_a_editar:
        context.user_data["campo_editando"] = "numero"
        mensaje = "Entendido, por favor, indica el nuevo número de la dirección."
    else:
        await update.message.reply_text("Opción no válida. Por favor, usa los botones.")
        return EDIT_DOMICILIO

    await update.message.reply_text(mensaje, reply_markup=ReplyKeyboardRemove())
    return EDIT_DOMICILIO


async def handle_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Recibe el nuevo valor, lo procesa con Gemini y vuelve al resumen."""
    campo = context.user_data.get("campo_editando")
    if not campo:
        return await edit_domicilio_menu(update, context)

    nuevo_valor = update.message.text.strip()
    
    error_validacion = validar_descripcion_domicilio(nuevo_valor)
    if error_validacion:
        await update.message.reply_text(f"{error_validacion} Por favor, intenta de nuevo.")
        return EDIT_DOMICILIO

    domicilio_actual = context.user_data.get("domicilio_completo", {})

    texto_a_analizar = f"Extrae solo el '{campo.replace('_', ' ')}' del siguiente texto: '{nuevo_valor}'"

    logger.info(f"Re-analizando domicilio con Gemini: '{texto_a_analizar}'")
    data = interpretar_domicilio(texto_a_analizar, gemini_model, logger)
    logger.info(f"Domicilio reinterpretado: {data}")

    valor_extraido = data.get(campo)

    if valor_extraido is not None and ((isinstance(valor_extraido, str) and valor_extraido != "desconocido") or isinstance(valor_extraido, int)):
        domicilio_actual[campo] = valor_extraido
    else:
        await update.message.reply_text(f"No pude entender el nuevo valor para '{campo.replace('_', ' ')}'. Por favor, intenta de nuevo de forma más clara.")
        return EDIT_DOMICILIO

    context.user_data["domicilio_completo"] = domicilio_actual
    context.user_data.pop("campo_editando", None)

    await update.message.reply_text("¡Dato actualizado!")
    return await show_summary_and_confirm(update, context)


async def back_to_summary(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Vuelve del menú de edición al resumen de confirmación."""
    logger.info("Usuario volvió del menú de edición al resumen.")
    return await show_summary_and_confirm(update, context)


async def confirm_reserva(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Confirma la reserva, busca un puerto disponible, lo reserva y actualiza la solicitud."""
    solicitud_id = context.user_data.get("solicitud_id")
    nap_cercana = context.user_data.get("nap_cercana")
    logger.info(f"Usuario confirmó reserva para solicitud {solicitud_id} en NAP {nap_cercana['id']}.")

    puerto = services.buscar_puerto_disponible(nap_cercana["id"])

    if not puerto:
        logger.warning(f"No se encontraron puertos disponibles para la NAP {nap_cercana['id']} al momento de reservar.")
        await update.message.reply_text(
            "¡Uy! Parece que alguien más fue más rápido. Justo se ocupó el último lugar.\n\n"
            "No te preocupes, te hemos añadido a la lista de espera y te avisaremos en cuanto se libere un cupo.",
            reply_markup=ReplyKeyboardRemove()
        )
        services.actualizar_estado_solicitud(solicitud_id, 'en lista de espera')
        context.user_data.clear()
        return ConversationHandler.END

    id_puerto_a_reservar = puerto['id_puerto']
    logger.info(f"Reservando puerto {id_puerto_a_reservar} para solicitud {solicitud_id}")

    reserva_exitosa = services.reservar_puerto(id_puerto_a_reservar, solicitud_id)

    if reserva_exitosa:
        await update.message.reply_text(
            "¡Reserva confirmada! ✅\n\n"
            "Un representante de soporte técnico se pondrá en contacto contigo a la brevedad para coordinar la instalación.\n\n"
            "¡Gracias por elegirnos!",
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        await update.message.reply_text("⚠️ Ocurrió un error al procesar tu reserva. Por favor, contacta a soporte.", reply_markup=ReplyKeyboardRemove())

    context.user_data.clear()
    return ConversationHandler.END


async def no_reservar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """El usuario decide no reservar, se actualiza la solicitud a 'cancelado'."""
    logger.info("Usuario decidió no continuar con la reserva.")
    
    solicitud_id = context.user_data.get("solicitud_id")
    if solicitud_id:
        services.actualizar_estado_solicitud(solicitud_id, 'cancelado')

    await update.message.reply_text(
        "Entendido. No hemos realizado ninguna reserva.\n\n"
        "Si cambias de opinión, puedes iniciar el proceso nuevamente con /start. ¡Que tengas un buen día!",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancela la conversación. Si ya se había creado una solicitud, la elimina."""
    logger.info("Usuario canceló el proceso de factibilidad.")

    solicitud_id = context.user_data.get("solicitud_id")
    if solicitud_id:
        logger.info(f"Usuario canceló el proceso. Eliminando solicitud {solicitud_id}.")
        services.eliminar_solicitud(solicitud_id)

    await update.message.reply_text(
        "❌ Proceso de factibilidad cancelado.",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END