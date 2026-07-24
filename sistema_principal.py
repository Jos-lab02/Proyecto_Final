import csv
import os
from datetime import date

import pandas as pd

import config
from modelos import Propiedad, Cliente, Transaccion

class SistemaInmobiliario:
    def __init__(self, modulo_erp, modulo_scm, modulo_crm):
        self.propiedades = {}      # id_propiedad -> Propiedad
        self.clientes = {}         # id_cliente -> Cliente
        self.transacciones = []    # lista de Transaccion, en orden cronologico
        self.erp = modulo_erp
        self.scm = modulo_scm
        self.crm = modulo_crm
        self._contador_clientes = 0
        self._contador_transacciones = 0

    # ------------------------------------------------------------------
    # Carga y limpieza del catalogo de propiedades
    # ------------------------------------------------------------------
    def cargar_propiedades_desde_csv(self, ruta_csv=None, tamano_muestra=None, semilla=None):
        ruta_csv = ruta_csv or config.RUTA_CSV_FUENTE
        tamano_muestra = config.TAMANO_MUESTRA_PROPIEDADES if tamano_muestra is None else tamano_muestra
        semilla = config.SEMILLA_ALEATORIA if semilla is None else semilla

        columnas = ["id", "type", "price", "sqfeet", "beds", "baths", "region",
                    "state", "cats_allowed", "dogs_allowed", "comes_furnished",
                    "laundry_options", "parking_options", "lat", "long"]

        print(f"Cargando catalogo de propiedades desde: {ruta_csv}")
        df = pd.read_csv(ruta_csv, usecols=columnas)

        df = df[(df["price"] >= config.PRECIO_MINIMO_VALIDO) & (df["price"] <= config.PRECIO_MAXIMO_VALIDO)]
        df = df[(df["sqfeet"] >= config.SQFEET_MINIMO_VALIDO) & (df["sqfeet"] <= config.SQFEET_MAXIMO_VALIDO)]
        df = df.dropna(subset=["region", "state", "type"]).copy()
        df["laundry_options"] = df["laundry_options"].fillna("no especifica")
        df["parking_options"] = df["parking_options"].fillna("no especifica")

        if tamano_muestra:
            df = df.sample(n=min(tamano_muestra, len(df)), random_state=semilla).reset_index(drop=True)
        else:
            df = df.reset_index(drop=True)

        for fila in df.itertuples(index=True):
            id_propiedad = f"P-{fila.Index + 1:05d}"
            propiedad = Propiedad(
                id_propiedad=id_propiedad,
                id_original=str(fila.id),
                tipo=fila.type,
                precio=fila.price,
                sqfeet=fila.sqfeet,
                beds=fila.beds,
                baths=fila.baths,
                region=fila.region,
                estado_ubicacion=fila.state,
                lat=fila.lat,
                longitud=getattr(fila, "long"),
                admite_gatos=fila.cats_allowed,
                admite_perros=fila.dogs_allowed,
                amueblada=fila.comes_furnished,
                opciones_lavanderia=fila.laundry_options,
                opciones_parqueo=fila.parking_options,
            )
            self.propiedades[id_propiedad] = propiedad

        conteo_por_tipo = df["type"].value_counts().to_dict()
        self.scm.registrar_stock_inicial(conteo_por_tipo)

        print(f"Catalogo cargado: {len(self.propiedades)} propiedades disponibles.")
        return len(self.propiedades)

    # ------------------------------------------------------------------
    # Gestion de clientes
    # ------------------------------------------------------------------
    def registrar_cliente(self, nombre, email, fecha_registro=None):
        self._contador_clientes += 1
        id_cliente = f"C-{self._contador_clientes:05d}"
        cliente = Cliente(id_cliente, nombre, email, fecha_registro or date.today())
        self.clientes[id_cliente] = cliente
        return cliente

    # ------------------------------------------------------------------
    # Nucleo del negocio: registrar una transaccion
    # ------------------------------------------------------------------
    def registrar_transaccion(self, id_cliente, id_propiedad, fecha=None, verbose=True):
        if id_cliente not in self.clientes:
            raise ValueError(f"Cliente no encontrado: {id_cliente}")
        if id_propiedad not in self.propiedades:
            raise ValueError(f"Propiedad no encontrada: {id_propiedad}")

        propiedad = self.propiedades[id_propiedad]
        if not propiedad.disponible:
            raise ValueError(f"La propiedad {id_propiedad} ya no esta disponible.")

        fecha = fecha or date.today()
        self._contador_transacciones += 1
        id_transaccion = f"T-{self._contador_transacciones:05d}"

        transaccion = Transaccion(
            id_transaccion=id_transaccion,
            id_cliente=id_cliente,
            id_propiedad=id_propiedad,
            tipo_propiedad=propiedad.tipo,
            fecha=fecha,
            monto=propiedad.precio,
        )
        self.transacciones.append(transaccion)
        propiedad.marcar_como_arrendada()
        cliente = self.clientes[id_cliente]

        if verbose:
            print(f"[SISTEMA PRINCIPAL] {id_transaccion}: {cliente.nombre} arrienda "
                  f"{propiedad.tipo} en {propiedad.region} ({id_propiedad}) "
                  f"por ${propiedad.precio:,.2f}/mes.")

        self.erp.registrar_ingreso_por_transaccion(transaccion, verbose=verbose)

        disponibles_mismo_tipo = len(self.propiedades_disponibles(tipo=propiedad.tipo))
        self.scm.verificar_stock(propiedad.tipo, disponibles_mismo_tipo, verbose=verbose)

        self.crm.notificar_actividad_cliente(cliente, fecha, verbose=verbose)

        return transaccion

    def propiedades_disponibles(self, tipo=None):
        resultado = [p for p in self.propiedades.values() if p.disponible]
        if tipo:
            resultado = [p for p in resultado if p.tipo == tipo]
        return resultado

    def evaluar_riesgo_clientes(self, fecha_referencia=None, verbose=True):
        fecha_referencia = fecha_referencia or date.today()
        return self.crm.evaluar_clientes(self.clientes, fecha_referencia, verbose=verbose)

    # ------------------------------------------------------------------
    # Persistencia de datos
    # ------------------------------------------------------------------
    def guardar_todo(self, carpeta=None):
        carpeta = carpeta or config.CARPETA_DATOS
        os.makedirs(carpeta, exist_ok=True)

        self._guardar_csv(os.path.join(carpeta, "propiedades.csv"),
                           [p.to_dict() for p in self.propiedades.values()])
        self._guardar_csv(os.path.join(carpeta, "clientes.csv"),
                           [c.to_dict() for c in self.clientes.values()])
        self._guardar_csv(os.path.join(carpeta, "transacciones.csv"),
                           [t.to_dict() for t in self.transacciones])
        self.erp.guardar_csv(os.path.join(carpeta, "asientos_contables.csv"))
        self.scm.guardar_csv(os.path.join(carpeta, "ordenes_compra.csv"))
        self.crm.guardar_csv(os.path.join(carpeta, "alertas_crm.csv"))
        print(f"Datos persistidos en: {carpeta}")

    @staticmethod
    def _guardar_csv(ruta, filas):
        if not filas:
            return
        with open(ruta, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
            escritor.writeheader()
            escritor.writerows(filas)
