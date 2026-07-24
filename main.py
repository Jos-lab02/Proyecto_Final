import random
from datetime import date

import config
from modulo_erp import ModuloERP
from modulo_scm import ModuloSCM
from modulo_crm import ModuloCRM
from sistema_principal import SistemaInmobiliario
import generador_simulacion
import rfm
import dashboard


def construir_sistema():
    erp = ModuloERP()
    scm = ModuloSCM()
    crm = ModuloCRM()
    return SistemaInmobiliario(erp, scm, crm)


def inicializar_demo(sistema):
    if sistema.propiedades:
        print("El sistema ya fue inicializado en esta sesión.\n")
        return

    sistema.cargar_propiedades_desde_csv()
    generador_simulacion.generar_clientes(sistema, config.NUMERO_CLIENTES_SIMULADOS)
    print(f"{len(sistema.clientes)} clientes simulados generados.")

    generador_simulacion.generar_historico_transacciones(
        sistema, config.NUMERO_TRANSACCIONES_HISTORICAS, config.DIAS_HISTORICO)

    print("\nEjecutando la consulta automatizada del Módulo CRM sobre la base de clientes...")
    sistema.evaluar_riesgo_clientes(verbose=True)

    sistema.guardar_todo()
    print()


def registrar_transaccion_en_vivo(sistema):
    if not sistema.propiedades:
        print("Primero ejecuta la opción 1 para cargar el catálogo y los datos simulados.\n")
        return

    disponibles = sistema.propiedades_disponibles()
    if not disponibles:
        print("No quedan propiedades disponibles en el catálogo.\n")
        return

    propiedad = random.choice(disponibles)
    cliente = random.choice(list(sistema.clientes.values()))

    print(f"\nPropiedad seleccionada:  {propiedad}")
    print(f"Cliente seleccionado:    {cliente}\n")
    input("Presiona ENTER para registrar la transacción en vivo... ")

    print()
    sistema.registrar_transaccion(cliente.id_cliente, propiedad.id_propiedad, fecha=date.today(), verbose=True)

    print("\nConsulta automatizada del Módulo CRM tras la transacción:")
    sistema.evaluar_riesgo_clientes(verbose=True)

    sistema.guardar_todo()
    print()


def ver_alertas_crm(sistema):
    if not sistema.clientes:
        print("Primero ejecuta la opción 1 para cargar el catálogo y los datos simulados.\n")
        return

    en_riesgo = [c for c in sistema.clientes.values() if c.estado == c.ESTADO_EN_RIESGO]
    print(f"\nClientes en riesgo de deserción: {len(en_riesgo)} de {len(sistema.clientes)}")
    for cliente in en_riesgo[:20]:
        dias = cliente.dias_inactivo(date.today())
        print(f"  - {cliente.nombre} ({cliente.id_cliente}): {dias} días sin transacciones")
    if len(en_riesgo) > 20:
        print(f"  ... y {len(en_riesgo) - 20} más (ver datos/alertas_crm.csv)")
    print()


def ver_segmentacion_rfm(sistema):
    if not sistema.transacciones:
        print("Todavía no hay transacciones registradas; primero ejecuta la opción 1.\n")
        return

    df_rfm = rfm.calcular_rfm(sistema.transacciones, sistema.clientes, date.today())
    print("\nDistribución de segmentos RFM:")
    print(df_rfm["segmento"].value_counts().to_string())
    print("\nTop 10 clientes por valor monetario:")
    print(df_rfm.head(10).to_string(index=False))

    ruta = config.CARPETA_DATOS / "segmentacion_rfm.csv"
    df_rfm.to_csv(ruta, index=False, encoding="utf-8")
    print(f"\nSegmentación completa guardada en: {ruta}\n")
    return df_rfm


def generar_dashboard_gerencial(sistema):
    if not sistema.transacciones:
        print("Todavía no hay transacciones registradas; primero ejecuta la opción 1.\n")
        return

    df_rfm = rfm.calcular_rfm(sistema.transacciones, sistema.clientes, date.today())
    ruta_salida = config.CARPETA_DATOS / "dashboard_gerencial.png"
    dashboard.generar_dashboard(sistema.transacciones, df_rfm, sistema.scm.ordenes_compra, str(ruta_salida))
    print()


def mostrar_menu():
    print("\n" + "=" * 60)
    print(" SISTEMA INMOBILIARIO ")
    print("=" * 60)
    print("1. Inicializar sistema ")
    print("2. Registrar nueva transacción EN VIVO ")
    print("3. Ver alertas del Módulo CRM ")
    print("4. Ver segmentación RFM ")
    print("5. Generar Dashboard Gerencial ")
    print("6. Salir")


def main():
    sistema = construir_sistema()

    acciones = {
        "1": lambda: inicializar_demo(sistema),
        "2": lambda: registrar_transaccion_en_vivo(sistema),
        "3": lambda: ver_alertas_crm(sistema),
        "4": lambda: ver_segmentacion_rfm(sistema),
        "5": lambda: generar_dashboard_gerencial(sistema),
    }

    while True:
        mostrar_menu()
        opcion = input("Elige una opción (1-6): ").strip()
        print()

        if opcion == "6":
            print("Hasta luego.")
            break
        accion = acciones.get(opcion)
        if accion is None:
            print("Opción no válida.\n")
            continue
        accion()


if __name__ == "__main__":
    main()
