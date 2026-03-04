def validar_numero_par(total_equipos):
    return total_equipos % 2 == 0


def generar_partidos(equipos):
    partidos = []

    for i in range(len(equipos)):
        for j in range(i + 1, len(equipos)):
            partidos.append((equipos[i]["id"], equipos[j]["id"]))

    return partidos


def calcular_tabla(partidos):
    tabla = {}

    for p in partidos:

        # Si no hay resultados aún, saltar
        if p["goles_local"] is None or p["goles_visitante"] is None:
            continue

        local_id = p["equipo_local_id"]
        visitante_id = p["equipo_visitante_id"]

        local_nombre = p["local_nombre"]
        visitante_nombre = p["visitante_nombre"]

        gl = int(p["goles_local"])
        gv = int(p["goles_visitante"])

        if local_nombre not in tabla:
            tabla[local_nombre] = {
                "puntos": 0,
                "jugados": 0,
                "goles_favor": 0,
                "goles_contra": 0
            }

        if visitante_nombre not in tabla:
            tabla[visitante_nombre] = {
                "puntos": 0,
                "jugados": 0,
                "goles_favor": 0,
                "goles_contra": 0
            }

        tabla[local_nombre]["jugados"] += 1
        tabla[visitante_nombre]["jugados"] += 1

        tabla[local_nombre]["goles_favor"] += gl
        tabla[local_nombre]["goles_contra"] += gv

        tabla[visitante_nombre]["goles_favor"] += gv
        tabla[visitante_nombre]["goles_contra"] += gl

        if gl > gv:
            tabla[local_nombre]["puntos"] += 3
        elif gv > gl:
            tabla[visitante_nombre]["puntos"] += 3
        else:
            tabla[local_nombre]["puntos"] += 1
            tabla[visitante_nombre]["puntos"] += 1

    return tabla