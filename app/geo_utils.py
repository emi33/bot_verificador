from asyncio.log import logger
import math
from . import services

# Fórmula de Haversine (distancia entre dos coordenadas)
def calcular_distancia(lat1, lon1, lat2, lon2):
    logger.info(f"Calculando distancia entre ({lat1}, {lon1}) y ({lat2}, {lon2})")
    R = 6371  # Radio de la Tierra en km
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c  # Retorna distancia en kilómetros


# Buscar NAP más cercana a la solicitud
def nap_mas_cercana(lat_user, lon_user, max_dist_km=0.3):
    logger.info(f"datos de ubicacion: ({lat_user}, {lon_user})")

    """
    Busca la NAP activa o llena más cercana dentro de un radio de 300 metros (0.3 km).
    Retorna un dict con los datos de la NAP o None si no hay NAP cercana.
    """
    try:        
        naps = services.buscar_naps_activas_o_llenas()
        if not naps:
            print("No hay NAPs activas registradas.")
            return None

        # 1. Calcular distancias y filtrar por radio de 300m
        naps_cercanas = []
        for nap in naps:
            dist = calcular_distancia(lat_user, lon_user, nap["latitud"], nap["longitud"])
            if dist <= max_dist_km:
                naps_cercanas.append((nap, dist))

        if not naps_cercanas:
            print(f"No se encontraron NAPs dentro de {max_dist_km * 1000} metros.")
            return None

        # 2. Separar NAPs por estado (activas y llenas)
        naps_activas = sorted([(nap, dist) for nap, dist in naps_cercanas if nap['estado_nap'] == 'activa'], key=lambda x: x[1])
        naps_llenas = sorted([(nap, dist) for nap, dist in naps_cercanas if nap['estado_nap'] == 'lleno'], key=lambda x: x[1])

        # 3. Priorizar: devolver la NAP activa más cercana si existe
        if naps_activas:
            nap_cercana, distancia_min = naps_activas[0]
            print(f"Prioridad: Devolviendo la NAP activa más cercana: #{nap_cercana['numero_nap']}")
        # 4. Si no hay activas, devolver la NAP llena más cercana
        elif naps_llenas:
            nap_cercana, distancia_min = naps_llenas[0]
            print(f"Fallback: Devolviendo la NAP llena más cercana: #{nap_cercana['numero_nap']}")
        else:
            # Esto no debería ocurrir si naps_cercanas no está vacío, pero es un buen seguro
            return None

        return {
            "id": nap_cercana["id_nap"],
            "numero_nap": nap_cercana["numero_nap"],
            "lat": nap_cercana["latitud"],
            "lon": nap_cercana["longitud"],
            "distancia_km": round(distancia_min, 3),
            "estado_nap": nap_cercana["estado_nap"]
        }

    except Exception as e:
        print(f"⚠️ Error al calcular NAP más cercana: {e}")
        return None
