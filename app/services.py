import datetime
import json
from zoneinfo import ZoneInfo
from .utils import get_mysql_connection
from .config import logger
from .geo_utils import nap_mas_cercana


def buscar_cliente_por_dni(dni: str) -> dict | None:
    """Busca un cliente por DNI en la base de datos."""
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT nombre, bool_morosidad FROM cliente_deudor WHERE dni = %s", (dni,))
            return cursor.fetchone()
    except Exception as e:
        logger.error(f"Error al buscar cliente por DNI {dni}: {e}")
        return None


def crear_solicitud(data: dict) -> int | None:
    """Crea un nuevo registro de solicitud y devuelve su ID."""
    argentina_tz = ZoneInfo("America/Argentina/Buenos_Aires")
    fecha_argentina = datetime.datetime.now(argentina_tz)
    
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO solicitud (
                    dni_cliente, estado_cliente, latitud, longitud, fecha_creacion,
                    tipo_domicilio, calle, numero, observaciones, estado_solicitud
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (
                data['dni'], data['estado_cliente'], data['lat'], data['lon'],
                fecha_argentina, # Solo enviamos fecha_creacion
                data['tipo_domicilio'], data['calle'], data['numero'],
                json.dumps(data['domicilio_completo']), "en proceso"
            ))
            connection.commit()
            solicitud_id = cursor.lastrowid
            logger.info(f"✅ Nueva solicitud creada (ID: {solicitud_id}) para DNI {data['dni']}.")
            return solicitud_id
    except Exception as e:
        logger.error(f"❌ Error al insertar solicitud para DNI {data.get('dni')}: {e}")
        return None


def actualizar_estado_solicitud(solicitud_id: int, estado: str):
    """Actualiza el estado de una solicitud."""
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            # La DB actualiza fecha_actualizacion automáticamente gracias a ON UPDATE CURRENT_TIMESTAMP
            sql = "UPDATE solicitud SET estado_solicitud = %s WHERE id = %s"
            cursor.execute(sql, (estado, solicitud_id))
            connection.commit()
            logger.info(f"Solicitud {solicitud_id} actualizada al estado '{estado}'.")
    except Exception as e:
        logger.error(f"Error al actualizar estado de solicitud {solicitud_id}: {e}")


def eliminar_solicitud(solicitud_id: int):
    """Elimina una solicitud de la base de datos."""
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM solicitud WHERE id = %s", (solicitud_id,))
            connection.commit()
            logger.info(f"Solicitud {solicitud_id} eliminada correctamente.")
    except Exception as e:
        logger.error(f"Error al eliminar solicitud {solicitud_id}: {e}")


def buscar_naps_activas_o_llenas() -> list:
    """Busca todas las NAPs con estado 'activa' o 'lleno'."""
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id_nap, numero_nap, latitud, longitud, estado_nap
                FROM nap 
                WHERE estado_nap IN ('activa', 'lleno')
            """)
            naps = cursor.fetchall()
            logger.info(f"Se encontraron {len(naps)} NAPs activas o llenas para evaluar.")
            return naps
    except Exception as e:
        logger.error(f"Error al buscar NAPs activas: {e}")
        return []


def buscar_puerto_disponible(nap_id: int) -> dict | None:
    """Busca un puerto disponible en una NAP específica."""
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id_puerto FROM puertos WHERE id_nap = %s AND puerto_estado = 'disponible' LIMIT 1",
                (nap_id,)
            )
            return cursor.fetchone()
    except Exception as e:
        logger.error(f"Error al buscar puerto disponible en NAP {nap_id}: {e}")
        return None


def reservar_puerto(puerto_id: int, solicitud_id: int) -> bool:
    """Reserva un puerto y lo asocia a una solicitud."""
    try:
        connection = get_mysql_connection()
        with connection.cursor() as cursor:
            # La DB actualiza fecha_actualizacion automáticamente en ambos UPDATEs
            # Actualizar el puerto a 'reservado'
            cursor.execute(
                "UPDATE puertos SET puerto_estado = 'reservado', id_solicitud = %s WHERE id_puerto = %s",
                (solicitud_id, puerto_id)
            )
            # Actualizar la solicitud a 'reservado'
            cursor.execute("UPDATE solicitud SET estado_solicitud = 'reservado' WHERE id = %s", (solicitud_id,))
            connection.commit()
            logger.info(f"Puerto {puerto_id} reservado para solicitud {solicitud_id}.")
            return True
    except Exception as e:
        logger.error(f"Error al reservar puerto {puerto_id}: {e}")
        return False


def procesar_factibilidad(solicitud_id: int, lat: float, lon: float) -> tuple[str, dict | None]:
    """
    Verifica la factibilidad de una solicitud buscando la NAP más cercana y actualiza su estado.

    Returns:
        Un tuple con el resultado y los datos de la NAP si aplica.
        Posibles resultados: ('FACTIBLE', nap_data), ('LISTA_DE_ESPERA', nap_data), ('SIN_COBERTURA', None)
    """
    logger.info(f"Procesando factibilidad para solicitud {solicitud_id} en ({lat}, {lon}).")
    
    nap_cercana = nap_mas_cercana(lat, lon)

    # Caso 1: No se encuentra ninguna NAP cercana
    if not nap_cercana:
        actualizar_estado_solicitud(solicitud_id, 'sin cobertura')
        logger.warning(f"No se encontraron NAPs cercanas para la solicitud {solicitud_id}.")
        return 'SIN_COBERTURA', None

    logger.info(f"📡 Solicitud {solicitud_id}: NAP más cercana encontrada: #{nap_cercana['numero_nap']} a {nap_cercana['distancia_km']} km (Estado: {nap_cercana['estado_nap']}).")

    # Caso 2: La NAP más cercana está llena
    if nap_cercana["estado_nap"] == "lleno":
        actualizar_estado_solicitud(solicitud_id, 'en lista de espera')
        return 'LISTA_DE_ESPERA', nap_cercana

    # Caso 3: La NAP está activa y con disponibilidad
    return 'FACTIBLE', nap_cercana