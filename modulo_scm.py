import csv
from datetime import date

import config

class ModuloSCM:
    def __init__(self):
        self.ordenes_compra = []
        self._contador = 0
        self.stock_inicial_por_tipo = {}

    def registrar_stock_inicial(self, conteo_por_tipo):
        self.stock_inicial_por_tipo = dict(conteo_por_tipo)

    def verificar_stock(self, tipo, disponibles_actuales, verbose=True):
        stock_inicial = self.stock_inicial_por_tipo.get(tipo, disponibles_actuales)
        umbral = max(1, int(stock_inicial * config.UMBRAL_STOCK_BAJO_PORCENTAJE))

        if disponibles_actuales >= umbral:
            return None

        self._contador += 1
        id_orden = f"OC-{self._contador:05d}"
        orden = {
            "id_orden": id_orden,
            "fecha": date.today(),
            "tipo_propiedad": tipo,
            "stock_disponible": disponibles_actuales,
            "stock_inicial": stock_inicial,
            "umbral_stock_bajo": umbral,
            "proveedor": "Proveedor Simulado S.A.",
        }
        self.ordenes_compra.append(orden)

        if verbose:
            print(f"  [MODULO SCM] Stock bajo de '{tipo}' ({disponibles_actuales} de {stock_inicial} "
                  f"iniciales, umbral {umbral}). {id_orden} generada automaticamente al proveedor simulado.")

        return orden

    def guardar_csv(self, ruta):
        if not self.ordenes_compra:
            return
        with open(ruta, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=self.ordenes_compra[0].keys())
            escritor.writeheader()
            escritor.writerows(self.ordenes_compra)
