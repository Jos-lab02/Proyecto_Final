import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

import config

sns.set_style("whitegrid")


def generar_dashboard(transacciones, df_rfm, ordenes_compra, ruta_salida, mostrar=True):
    fig, ejes = plt.subplots(1, 3, figsize=(18, 5.5))
    fig.suptitle("Tablero de Control Gerencial - Inmobiliaria", fontsize=16, fontweight="bold")

    _grafico_ventas_en_el_tiempo(transacciones, ejes[0])
    _grafico_segmentos_rfm(df_rfm, ejes[1])
    _grafico_ordenes_compra(ordenes_compra, ejes[2])

    plt.tight_layout(rect=(0, 0, 1, 0.94))

    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    plt.savefig(ruta_salida, dpi=150)
    print(f"Dashboard guardado en: {ruta_salida}")

    if mostrar:
        plt.show()
    else:
        plt.close(fig)


def _grafico_ventas_en_el_tiempo(transacciones, ax):
    """Grafico 1: evolucion temporal de arriendos (Ventas/Operaciones)."""
    if not transacciones:
        ax.set_title("Arriendos por período\n(sin datos todavía)")
        ax.set_xticks([])
        ax.set_yticks([])
        return

    df = pd.DataFrame([{"fecha": t.fecha, "monto": t.monto} for t in transacciones])
    df["fecha"] = pd.to_datetime(df["fecha"])
    serie = df.set_index("fecha").resample(config.FRECUENCIA_DASHBOARD)["monto"].count()

    etiqueta_periodo = "Semana" if config.FRECUENCIA_DASHBOARD == "W" else "Día"
    ancho = 5 if config.FRECUENCIA_DASHBOARD == "W" else 0.8
    ax.bar(serie.index, serie.values, width=ancho, color="#2E86AB")
    ax.set_title("Arriendos por período\n(Ventas/Operaciones)")
    ax.set_xlabel(etiqueta_periodo)
    ax.set_ylabel("N° de transacciones")
    ax.tick_params(axis="x", rotation=45)


def _grafico_segmentos_rfm(df_rfm, ax):
    """Grafico 2: distribucion de segmentos RFM (Fase 3)."""
    if df_rfm is None or df_rfm.empty:
        ax.set_title("Segmentación de clientes (RFM)\n(sin datos todavía)")
        ax.set_xticks([])
        ax.set_yticks([])
        return

    conteo = df_rfm["segmento"].value_counts()
    colores = sns.color_palette("Set2", len(conteo))
    ax.pie(conteo.values, labels=conteo.index, autopct="%1.0f%%", colors=colores, startangle=90)
    ax.set_title("Segmentación de clientes (RFM)")


def _grafico_ordenes_compra(ordenes_compra, ax):
    """Grafico 3: indicador SCM - tipos de propiedad mas pedidos a
    proveedores (una de las dos opciones de KPI que ofrece el enunciado)."""
    if not ordenes_compra:
        ax.set_title("Órdenes de compra a\nproveedores (SCM)")
        ax.text(0.5, 0.5, "Aún no se han generado\nórdenes de compra",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
        return

    df = pd.DataFrame(ordenes_compra)
    conteo = df["tipo_propiedad"].value_counts()
    sns.barplot(x=conteo.values, y=conteo.index, hue=conteo.index,
                palette="mako", legend=False, ax=ax)
    ax.set_title("Tipos de propiedad más solicitados\na proveedores (SCM)")
    ax.set_xlabel("N° de órdenes de compra generadas")
    ax.set_ylabel("Tipo de propiedad")
