import re
from typing import Optional


def validar_dni(dni: str) -> Optional[str]:
    """
    Valida el DNI ingresado.
    Retorna un mensaje de error si es inválido, o None si es válido.
    """
    # 1. Validar que solo contenga números
    if not dni.isdigit():
        return "El DNI debe contener solo números, sin puntos, espacios ni letras. Por favor, intenta de nuevo."

    # 2. Validar la longitud
    if len(dni) != 8:
        return f"El DNI debe tener 8 dígitos. El que ingresaste tiene {len(dni)}. Por favor, intenta de nuevo."

    return None


def validar_descripcion_domicilio(texto: str) -> Optional[str]:
    """
    Valida el texto de descripción del domicilio.
    Retorna un mensaje de error si es inválido, o None si es válido.
    """
    # 1. Validar longitud máxima
    if len(texto) > 100:
        return "La descripción es demasiado larga. Por favor, intenta con un máximo de 100 caracteres."

    # 2. Validar que solo contenga letras, espacios, tildes y números
    if re.search(r"[^a-zA-ZáéíóúÁÉÍÓÚñÑ0-9\s]", texto):
        return "⚠️ Solo se permiten letras, números y espacios. No uses símbolos especiales."

    # 3. Validar que no haya números demasiado largos (más de 5 dígitos consecutivos)
    if re.search(r"\d{6,}", texto):
        return "⚠️ El número ingresado es demasiado largo. Solo se permiten números de hasta 5 dígitos seguidos."

    return None