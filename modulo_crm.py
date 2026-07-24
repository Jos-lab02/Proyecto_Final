import csv

import config
from modelos import Cliente


class ModuloCRM:
    def __init__(self):
        self.alertas = []
        self._contador = 0

    def notificar_actividad_cliente(self, cliente, fecha, verbose=True):
        estaba_en_riesgo = cliente.estado == Cliente.ESTADO_EN_RIESGO
        cliente.fecha_ultima_transaccion = fecha
        if estaba_en_riesgo:
            cliente.estado = Cliente.ESTADO_ACTIVO
            if verbose:
                print(f"  [MODULO CRM] {cliente.nombre} reactivado: ya no esta en riesgo de desercion.")

    def evaluar_clientes(self, clientes, fecha_referencia, verbose=True):
        nuevas_alertas = []
        for cliente in clientes.values():
            if cliente.estado == Cliente.ESTADO_EN_RIESGO:
                continue
            dias = cliente.dias_inactivo(fecha_referencia)
            if dias >= config.UMBRAL_DIAS_INACTIVIDAD:
                cliente.estado = Cliente.ESTADO_EN_RIESGO
                self._contador += 1
                id_alerta = f"AL-{self._contador:05d}"
                alerta = {
                    "id_alerta": id_alerta,
                    "fecha_alerta": fecha_referencia,
                    "id_cliente": cliente.id_cliente,
                    "nombre_cliente": cliente.nombre,
                    "dias_inactivo": dias,
                    "mensaje": "Cliente en Riesgo de Desercion",
                }
                self.alertas.append(alerta)
                nuevas_alertas.append(alerta)
                if verbose:
                    print(f"  [MODULO CRM] {id_alerta}: {cliente.nombre} en RIESGO DE DESERCION "
                          f"({dias} dias sin transacciones).")

        if verbose and not nuevas_alertas:
            print("  [MODULO CRM] Consulta automatizada completada: no hay nuevos clientes en riesgo.")

        return nuevas_alertas

    def guardar_csv(self, ruta):
        if not self.alertas:
            return
        with open(ruta, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=self.alertas[0].keys())
            escritor.writeheader()
            escritor.writerows(self.alertas)
