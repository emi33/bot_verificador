import json
import re

# Nota: Se elimina la dependencia de 'w2n' (word2number) y se delega la conversión
# de números escritos en texto al modelo Gemini a través del prompt.

def interpretar_domicilio(texto_usuario, gemini_model, logger=None):
    """
    Analiza un texto de usuario para extraer su domicilio usando un modelo LLM.

    Args:
        texto_usuario (str): El texto que contiene la información del domicilio.
        gemini_model: El objeto del modelo Gemini para generar contenido.
        logger (object, optional): Objeto logger para registrar información.

    Returns:
        dict: Un diccionario con los campos 'tipo_domicilio', 'calle', y 'numero'.
    """
    
    # 1. Prompt Mejorado: Se exige que la única salida sea el JSON.
    prompt = f"""
    Analiza el siguiente texto de un usuario para extraer la información de su domicilio.
    Devuelve **SOLO** un objeto JSON con los campos "tipo_domicilio", "calle" y "numero".
    No añadas ningún texto explicativo, markdown (como ```json) o comentarios adicionales.

    Reglas de Extracción:
    1.  `tipo_domicilio`: Estandariza el tipo de domicilio a uno de los siguientes valores: "casa", "departamento", "oficina", "local", "edificio", "barrio_privado", "otro". Si no se menciona un tipo, el valor debe ser "desconocido".
    2.  `calle`: Extrae el nombre completo de la calle o avenida.
    3.  `numero`: Extrae el número de la dirección. **SIEMPRE conviértelo a número entero (int), incluso si está escrito en palabras** (ej: "mil doscientos" -> 1200). Si no hay número, usa `null`.
    4.  **Regla de Sentido Común**: Ignora las partes del texto que mencionen lugares físicamente imposibles (ej: "el sol", "la luna"). Extrae cualquier otra información de domicilio válida que esté presente. Si la única información es el lugar imposible, entonces devuelve los campos como nulos o desconocidos.
    5.  **Regla Especial "Sin Número"**: Si el usuario indica explícitamente que no tiene número (ej: "sin número", "s/n"), el valor de `numero` debe ser el string "s/n".
    6.  **Regla de Contexto**: Si el texto contiene datos previos, **combina** esos datos con la nueva información. La información más reciente tiene prioridad solo si **corrige** un dato existente. Si la nueva información solo añade datos faltantes, conserva los datos previos.

    Ejemplos de Formato y Conversión:
    Texto: "es un complejo departamental en avenida san martín mil doscientos"
    JSON: {{"tipo_domicilio": "edificio", "calle": "avenida san martín", "numero": 1200}}

    Texto: "es un colegio"
    JSON: {{"tipo_domicilio": "otro", "calle": null, "numero": null}}

    Texto: "Avenida Siempreviva 742, es una casa"
    JSON: {{"tipo_domicilio": "casa", "calle": "Avenida Siempreviva", "numero": 742}}

    Texto: "Es una casa en la calle Los Horneros sin número"
    JSON: {{"tipo_domicilio": "casa", "calle": "Los Horneros", "numero": "s/n"}}

    Texto: "vivo en el sol"
    JSON: {{"tipo_domicilio": "desconocido", "calle": null, "numero": null}}

    Texto: "Es una casa en el planeta marte, en la calle Rivadavia 450"
    JSON: {{"tipo_domicilio": "casa", "calle": "Rivadavia", "numero": 450}}

    Texto: "Los datos previos son: [número: 123]. La nueva información que agrega o corrige el usuario es: 'es una casa en la calle falsa'"
    JSON: {{"tipo_domicilio": "casa", "calle": "calle falsa", "numero": 123}}

    Texto: "{texto_usuario}"
    JSON:
    """
    
    # 2. Llamada al modelo
    response = gemini_model.generate_content(prompt)
    texto = response.text.strip()
    
    if logger:
        logger.info(f"Respuesta de Gemini para domicilio: {texto}")

    # 3. Limpieza y Parseo del JSON
    # Intentamos encontrar el objeto JSON más grande.
    # Dado el prompt estricto, es probable que la respuesta sea el JSON directo.
    
    # Intentamos primero parsear el texto directo
    try:
        data = json.loads(texto)
        return data
    except json.JSONDecodeError:
        # Si falla, buscamos el primer y último corchete para intentar sanearlo.
        # Esto maneja el caso de que el modelo haya añadido accidentalmente un prefijo/sufijo.
        match = re.search(r'\{.*\}', texto, re.DOTALL)
        if match:
            json_text = match.group(0).strip()
            # Intentamos una limpieza final de caracteres no deseados (ej: comillas invertidas)
            json_text = json_text.replace('```json', '').replace('```', '').strip()
            
            try:
                data = json.loads(json_text)
                return data
            except:
                pass # Si sigue fallando, pasamos al default

    # 4. Retorno por Defecto (Fall-back)
    # Si todo falla, devolvemos un objeto por defecto.
    return {"tipo_domicilio": "desconocido", "calle": None, "numero": None}


def generar_resumen_domicilio_ia(domicilio_data, logger=None):
    """
    Genera un resumen con formato fijo de los datos del domicilio.
    """
    tipo_domicilio = domicilio_data.get('tipo_domicilio', 'No especificado').capitalize()
    calle = domicilio_data.get('calle', 'No especificada')
    numero = domicilio_data.get('numero', 'No especificado')

    resumen = (
        "Perfecto, he registrado los siguientes datos para tu domicilio:\n\n"
        "**DATOS RECIBIDOS:**\n"
        f"- Tipo de Domicilio: *{tipo_domicilio}*\n"
        f"- Calle: *{calle}*\n"
        f"- Número: *{numero}*\n\n"
        "¿Es todo correcto?"
    )

    if logger:
        logger.info(f"Resumen de domicilio generado (formato fijo): {resumen}")
    return resumen