from flask import Flask, render_template, request, redirect
from data.database import get_connection
from services.torneo_service import validar_numero_par, generar_partidos, calcular_tabla

app = Flask(__name__)

# ================= INICIO =================
@app.route("/")
def inicio():
    return render_template("inicio.html")


# ================= EQUIPOS =================
@app.route("/equipos", methods=["GET", "POST"])
def equipos():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        nombre = request.form["nombre"]
        cursor.execute("INSERT INTO equipos (nombre) VALUES (%s)", (nombre,))
        conn.commit()

    cursor.execute("SELECT * FROM equipos")
    equipos = cursor.fetchall()

    conn.close()
    return render_template("equipos.html", equipos=equipos)


# ================= TORNEO =================
@app.route("/torneo")
def torneo():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute("""
        SELECT p.id,
               e1.nombre AS local_nombre,
               e2.nombre AS visitante_nombre,
               p.goles_local,
               p.goles_visitante
        FROM partidos p
        JOIN equipos e1 ON p.equipo_local_id = e1.id
        JOIN equipos e2 ON p.equipo_visitante_id = e2.id
    """)

    partidos = cursor.fetchall()

    cursor.close()
    conexion.close()

    return render_template("torneo.html", partidos=partidos)


@app.route("/generar_torneo", methods=["POST"])
def generar_torneo():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    # 1️⃣ Obtener equipos
    cursor.execute("SELECT * FROM equipos")
    equipos = cursor.fetchall()

    # 2️⃣ Validar número par
    if not validar_numero_par(len(equipos)):
        return "El número de equipos debe ser par"

    # 🔥 3️⃣ BORRAR partidos anteriores (AQUÍ VA)
    cursor.execute("DELETE FROM partidos")

    # 4️⃣ Generar nuevos enfrentamientos
    partidos = generar_partidos(equipos)

    # 5️⃣ Insertarlos en la base de datos
    for local, visitante in partidos:
        cursor.execute("""
            INSERT INTO partidos (equipo_local_id, equipo_visitante_id)
            VALUES (%s, %s)
        """, (local, visitante))

    conexion.commit()
    cursor.close()
    conexion.close()

    return redirect("/torneo")


@app.route("/registrar_resultado/<int:id>", methods=["POST"])
def registrar_resultado(id):
    goles_local = request.form["goles_local"]
    goles_visitante = request.form["goles_visitante"]

    conexion = get_connection()
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE partidos
        SET goles_local = %s,
            goles_visitante = %s
        WHERE id = %s
    """, (goles_local, goles_visitante, id))

    conexion.commit()
    cursor.close()
    conexion.close()

    return redirect("/tabla")

# ================= TABLA =================
@app.route("/tabla")
def tabla():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    # Traer partidos con nombres
    cursor.execute("""
        SELECT p.*,
               e1.nombre AS local_nombre,
               e2.nombre AS visitante_nombre
        FROM partidos p
        JOIN equipos e1 ON p.equipo_local_id = e1.id
        JOIN equipos e2 ON p.equipo_visitante_id = e2.id
    """)
    partidos = cursor.fetchall()

    tabla = calcular_tabla(partidos)

    # Ordenar por puntos
    tabla_ordenada = sorted(
        tabla.items(),
        key=lambda x: x[1]["puntos"],
        reverse=True
    )

    cursor.close()
    conexion.close()

    return render_template("tabla.html", tabla=tabla_ordenada)


@app.route("/guardar_resultados", methods=["POST"])
def guardar_resultados():
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    # Traer todos los partidos
    cursor.execute("SELECT id FROM partidos")
    partidos = cursor.fetchall()

    for partido in partidos:
        partido_id = partido["id"]

        goles_local = request.form.get(f"goles_local_{partido_id}")
        goles_visitante = request.form.get(f"goles_visitante_{partido_id}")

        if goles_local is not None and goles_visitante is not None:
            cursor.execute("""
                UPDATE partidos
                SET goles_local = %s,
                    goles_visitante = %s
                WHERE id = %s
            """, (goles_local, goles_visitante, partido_id))

    conexion.commit()
    cursor.close()
    conexion.close()

    return redirect("/tabla")


if __name__ == "__main__":
    app.run(debug=True)