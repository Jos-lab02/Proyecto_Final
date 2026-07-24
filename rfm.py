import pandas as pd

COLUMNAS_SALIDA = ["id_cliente", "nombre", "recencia_dias", "frecuencia",
                    "monetario", "R", "F", "M", "segmento"]


def calcular_rfm(transacciones, clientes, fecha_referencia):
    if not transacciones:
        return pd.DataFrame(columns=COLUMNAS_SALIDA)

    df = pd.DataFrame([{
        "id_cliente": t.id_cliente,
        "fecha": pd.to_datetime(t.fecha),
        "monto": t.monto,
    } for t in transacciones])

    rfm = df.groupby("id_cliente").agg(
        ultima_fecha=("fecha", "max"),
        frecuencia=("fecha", "count"),
        monetario=("monto", "sum"),
    ).reset_index()

    fecha_referencia_ts = pd.to_datetime(fecha_referencia)
    rfm["recencia_dias"] = (fecha_referencia_ts - rfm["ultima_fecha"]).dt.days

    rfm["R"] = _puntaje_quintil(rfm["recencia_dias"], mayor_es_mejor=False)
    rfm["F"] = _puntaje_quintil(rfm["frecuencia"], mayor_es_mejor=True)
    rfm["M"] = _puntaje_quintil(rfm["monetario"], mayor_es_mejor=True)

    rfm["segmento"] = rfm.apply(_etiquetar_segmento, axis=1)
    rfm["nombre"] = rfm["id_cliente"].map(lambda cid: clientes[cid].nombre if cid in clientes else cid)

    return rfm[COLUMNAS_SALIDA].sort_values("monetario", ascending=False).reset_index(drop=True)


def _puntaje_quintil(serie, mayor_es_mejor):
    if serie.nunique() < 2:
        return pd.Series([3] * len(serie), index=serie.index)
    try:
        etiquetas = pd.qcut(serie.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    except ValueError:
        etiquetas = pd.Series([3] * len(serie), index=serie.index)
    return etiquetas if mayor_es_mejor else (6 - etiquetas)


def _etiquetar_segmento(fila):
    r, f, m = fila["R"], fila["F"], fila["M"]
    if r >= 4 and f >= 4 and m >= 4:
        return "VIP"
    if r <= 2 and f >= 3:
        return "Recuperable"
    if r <= 2 and f <= 2:
        return "Perdido"
    if r >= 4 and f <= 2:
        return "Nuevo"
    return "Regular"
