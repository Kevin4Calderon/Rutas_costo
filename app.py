# =========================================
# VIAJE EN CARRETERA CON BÚSQUEDA A*
# =========================================

from flask import Flask, request, render_template_string
from arbol import Nodo
from math import sin, cos, acos
from functools import cmp_to_key
import os

app = Flask(__name__)

# =========================================
# DATOS INICIALES
# =========================================

conexiones = {

    'Jiloyork': {
        'CDMX': 125,
        'QRO': 513
    },

    'MORELOS': {
        'QRO': 524
    },

    'CDMX': {
        'Jiloyork': 125,
        'QRO': 423,
        'HGO': 491
    },

    'HGO': {
        'CDMX': 491,
        'QRO': 356,
        'MEXICALI': 309,
        'MTY': 346
    },

    'QRO': {
        'SLP': 203,
        'MORELOS': 514,
        'Jiloyork': 513,
        'CDMX': 423,
        'MTY': 603,
        'SONORA': 437,
        'HGO': 356,
        'MEXICALI': 313,
        'AGS': 599
    },

    'SLP': {
        'AGS': 390,
        'QRO': 203
    },

    'AGS': {
        'SLP': 390,
        'QRO': 599
    },

    'SONORA': {
        'QRO': 437,
        'MEXICALI': 394
    },

    'MEXICALI': {
        'MTY': 296,
        'HGO': 309,
        'QRO': 313
    },

    'MTY': {
        'MEXICALI': 296,
        'QRO': 603,
        'HGO': 346
    }
}

# =========================================
# COORDENADAS
# =========================================

coord = {

    'Jiloyork': (
        19.952408902750292,
        -99.53304570197712
    ),

    'CDMX': (
        19.432684900517486,
        -99.13333701698
    ),

    'QRO': (
        20.587956563302367,
        -100.38793290667115
    ),

    'MORELOS': (
        18.930555912984644,
        -99.22237799899486
    ),

    'HGO': (
        20.127000042049925,
        -98.73156416258126
    ),

    'AGS': (
        21.856150731885958,
        -102.28915655184271
    ),

    'SLP': (
        22.151749211629454,
        -100.97643458591887
    ),

    'SONORA': (
        29.07865856228773,
        -110.94760761628041
    ),

    'MEXICALI': (
        32.624538,
        -115.452262
    ),

    'MTY': (
        25.66616067388393,
        -100.32880810205152
    )
}

solucion = ""

# =========================================
# DISTANCIA GEOGRÁFICA
# =========================================

def geodist(lat1, lon1, lat2, lon2):

    grad_rad = 0.0174539
    rad_grad = 57.29577951

    longitud = lon1 - lon2

    val = (
        (sin(lat1 * grad_rad) * sin(lat2 * grad_rad))
        +
        (
            cos(lat1 * grad_rad)
            * cos(lat2 * grad_rad)
            * cos(longitud * grad_rad)
        )
    )

    return (acos(val) * rad_grad) * 111.32

# =========================================
# COMPARADOR A*
# =========================================

def compara(x, y):

    lat1 = coord[x.get_datos()][0]
    lon1 = coord[x.get_datos()][1]

    lat2 = coord[solucion][0]
    lon2 = coord[solucion][1]

    d = int(geodist(lat1, lon1, lat2, lon2))

    c1 = x.get_costo() + d

    lat1 = coord[y.get_datos()][0]
    lon1 = coord[y.get_datos()][1]

    d = int(geodist(lat1, lon1, lat2, lon2))

    c2 = y.get_costo() + d

    return c1 - c2

# =========================================
# BÚSQUEDA A*
# =========================================

def buscar_solucion_A(conexiones, estado_inicial, solucion_busqueda):

    global solucion

    solucion = solucion_busqueda

    nodos_visitados = []

    nodos_frontera = []

    nodo_inicial = Nodo(estado_inicial)

    nodo_inicial.set_costo(0)

    nodos_frontera.append(nodo_inicial)

    while len(nodos_frontera) != 0:

        nodos_frontera = sorted(
            nodos_frontera,
            key=cmp_to_key(compara)
        )

        nodo = nodos_frontera.pop(0)

        nodos_visitados.append(nodo)

        if nodo.get_datos() == solucion_busqueda:

            return nodo

        dato_nodo = nodo.get_datos()

        lista_hijos = []

        for un_hijo in conexiones[dato_nodo]:

            hijo = Nodo(un_hijo)

            hijo.set_padre(nodo)

            costo = conexiones[dato_nodo][un_hijo]

            hijo.set_costo(
                nodo.get_costo() + costo
            )

            lista_hijos.append(hijo)

            if not hijo.en_lista(nodos_visitados):

                if not hijo.en_lista(nodos_frontera):

                    nodos_frontera.append(hijo)

        nodo.set_hijos(lista_hijos)

    return None

# =========================================
# HTML
# =========================================

HTML = """

<!DOCTYPE html>
<html>

<head>

    <title>Busqueda A*</title>

    <style>

        body{
            font-family: Arial;
            margin:40px;
            background:#f2f2f2;
        }

        .box{
            background:white;
            padding:20px;
            border-radius:10px;
            margin-bottom:20px;
        }

        input,button{
            padding:10px;
            margin:5px;
        }

    </style>

</head>

<body>

    <div class="box">

        <h2>Buscar Ruta</h2>

        <form method="POST" action="/buscar">

            <input type="text" name="inicio" placeholder="Inicio" required>

            <input type="text" name="destino" placeholder="Destino" required>

            <button type="submit">
                Buscar Ruta
            </button>

        </form>

    </div>

    <div class="box">

        <h2>Agregar Nueva Conexion</h2>

        <form method="POST" action="/agregar">

            <input type="text" name="nuevo_estado" placeholder="Nuevo Estado" required>

            <input type="text" name="conectar_con" placeholder="Conectar con" required>

            <input type="number" name="costo" placeholder="Costo" required>

            <input type="text" name="lat" placeholder="Latitud Nuevo Estado" required>

            <input type="text" name="lon" placeholder="Longitud Nuevo Estado" required>

            <button type="submit">
                Agregar Conexion
            </button>

        </form>

    </div>

    {% if resultado %}

        <div class="box">

            <h2>Resultado</h2>

            <p>
                <strong>Ruta:</strong>
                {{ resultado }}
            </p>

            <p>
                <strong>Costo:</strong>
                {{ costo }}
            </p>

        </div>

    {% endif %}

</body>

</html>

"""

# =========================================
# INDEX
# =========================================

@app.route("/")
def index():

    return render_template_string(HTML)

# =========================================
# BUSCAR RUTA
# =========================================

@app.route("/buscar", methods=["POST"])
def buscar():

    inicio = request.form["inicio"]

    destino = request.form["destino"]

    if inicio not in conexiones or destino not in conexiones:

        return render_template_string(
            HTML,
            resultado="Uno de los estados no existe",
            costo=0
        )

    nodo_solucion = buscar_solucion_A(
        conexiones,
        inicio,
        destino
    )

    if nodo_solucion is None:

        return render_template_string(
            HTML,
            resultado="No se encontró ruta",
            costo=0
        )

    resultado = []

    nodo = nodo_solucion

    while nodo.get_padre() is not None:

        resultado.append(
            nodo.get_datos()
        )

        nodo = nodo.get_padre()

    resultado.append(inicio)

    resultado.reverse()

    return render_template_string(
        HTML,
        resultado=resultado,
        costo=nodo_solucion.get_costo()
    )

# =========================================
# AGREGAR NUEVA CONEXIÓN
# =========================================

@app.route("/agregar", methods=["POST"])
def agregar():

    nuevo_estado = request.form["nuevo_estado"]

    conectar_con = request.form["conectar_con"]

    costo = int(request.form["costo"])

    lat = float(request.form["lat"])

    lon = float(request.form["lon"])

    # verificar que exista el estado
    if conectar_con not in conexiones:

        return render_template_string(
            HTML,
            resultado="El estado para conectar no existe",
            costo=0
        )

    # evitar conectarse consigo mismo
    if nuevo_estado == conectar_con:

        return render_template_string(
            HTML,
            resultado="No puedes conectar un estado consigo mismo",
            costo=0
        )

    # agregar coordenadas solo si no existe
    if nuevo_estado not in coord:

        coord[nuevo_estado] = [lat, lon]

    # crear estado si no existe
    if nuevo_estado not in conexiones:

        conexiones[nuevo_estado] = {}

    # conexión bidireccional
    conexiones[nuevo_estado][conectar_con] = costo

    conexiones[conectar_con][nuevo_estado] = costo

    return render_template_string(
        HTML,
        resultado=f"{nuevo_estado} conectado con {conectar_con}",
        costo=costo
    )

# =========================================
# RUN
# =========================================

if __name__ == "__main__":

    port = int(
        os.environ.get("PORT", 5000)
    )

    app.run(
        host="0.0.0.0",
        port=port
    )