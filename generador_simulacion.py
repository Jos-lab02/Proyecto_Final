import random
import unicodedata
from datetime import date, timedelta

import config

NOMBRES = [
    "Maria", "Jose", "Ana", "Luis", "Carla", "Carlos", "Sofia", "Diego",
    "Valentina", "Andres", "Camila", "Javier", "Daniela", "Fernando",
    "Gabriela", "Ricardo", "Paula", "Esteban", "Lucia", "Mateo",
    "Isabella", "Sebastian", "Renata", "Pablo", "Antonella", "Emilio",
    "Ximena", "Nicolas", "Fernanda", "Alejandro",
]

APELLIDOS = [
    "Perez", "Gonzalez", "Rodriguez", "Lopez", "Martinez", "Garcia",
    "Sanchez", "Torres", "Ramirez", "Flores", "Vega", "Castro",
    "Ortiz", "Morales", "Chavez", "Herrera", "Vargas", "Romero",
    "Suarez", "Aguilar", "Paredes", "Salazar", "Mendoza", "Rojas",
    "Guerrero", "Nunez", "Cordova", "Zambrano", "Andrade", "Espinoza",
]


def generar_clientes(sistema, cantidad, semilla=None):
    semilla = config.SEMILLA_ALEATORIA if semilla is None else semilla
    random.seed(semilla)
    hoy = date.today()

    for indice in range(cantidad):
        nombre_completo = f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}"
        email = _generar_email(nombre_completo, indice)
        fecha_registro = hoy - timedelta(days=random.randint(30, config.DIAS_HISTORICO + 200))
        sistema.registrar_cliente(nombre_completo, email, fecha_registro)


def _generar_email(nombre_completo, indice):
    base = nombre_completo.lower().replace(" ", ".")
    base = _quitar_tildes(base)
    return f"{base}{indice}@correo-cliente.com"


def _quitar_tildes(texto):
    forma_normalizada = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in forma_normalizada if not unicodedata.combining(c))


def generar_historico_transacciones(sistema, cantidad, dias_hacia_atras, semilla=None):
    semilla = (config.SEMILLA_ALEATORIA + 1) if semilla is None else semilla
    random.seed(semilla)
    hoy = date.today()
    ids_clientes = list(sistema.clientes.keys())

    if not ids_clientes:
        print("No hay clientes registrados; no se puede generar el historico.")
        return

    fechas = sorted(hoy - timedelta(days=random.randint(0, dias_hacia_atras)) for _ in range(cantidad))

    generadas = 0
    for fecha in fechas:
        disponibles = sistema.propiedades_disponibles()
        if not disponibles:
            print("Se agotaron las propiedades disponibles; se detiene la simulacion del historico.")
            break
        propiedad = random.choice(disponibles)
        id_cliente = random.choice(ids_clientes)
        sistema.registrar_transaccion(id_cliente, propiedad.id_propiedad, fecha=fecha, verbose=False)
        generadas += 1

    print(f"Historico simulado: {generadas} transacciones generadas en los ultimos {dias_hacia_atras} dias.")
