import csv


class ModuloERP:
    def __init__(self, saldo_inicial_caja_chica=0.0):
        self.caja_chica = float(saldo_inicial_caja_chica)
        self.asientos_contables = []
        self._contador = 0

    def registrar_ingreso_por_transaccion(self, transaccion, verbose=True):
        self._contador += 1
        id_asiento = f"AC-{self._contador:05d}"
        self.caja_chica += transaccion.monto

        asiento = {
            "id_asiento": id_asiento,
            "fecha": transaccion.fecha,
            "concepto": f"Ingreso por arriendo - {transaccion.id_transaccion}",
            "id_transaccion": transaccion.id_transaccion,
            "monto": transaccion.monto,
            "saldo_caja_chica": self.caja_chica,
        }
        self.asientos_contables.append(asiento)

        if verbose:
            print(f"  [MODULO ERP] {id_asiento} generado: +${transaccion.monto:,.2f}. "
                  f"Caja chica actualizada: ${self.caja_chica:,.2f}")

        return asiento

    def guardar_csv(self, ruta):
        if not self.asientos_contables:
            return
        with open(ruta, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=self.asientos_contables[0].keys())
            escritor.writeheader()
            escritor.writerows(self.asientos_contables)
