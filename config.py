from pathlib import Path

# --- Rutas ---
CARPETA_BASE = Path(__file__).resolve().parent
CARPETA_DATOS = CARPETA_BASE / "datos"
RUTA_CSV_FUENTE = CARPETA_DATOS / "housing.csv"

# --- Carga y limpieza del catalogo de propiedades (housing.csv) ---
TAMANO_MUESTRA_PROPIEDADES = 400
SEMILLA_ALEATORIA = 42

# Se descartan filas fuera de estos rangos.
PRECIO_MINIMO_VALIDO = 100
PRECIO_MAXIMO_VALIDO = 20000
SQFEET_MINIMO_VALIDO = 100
SQFEET_MAXIMO_VALIDO = 10000

# --- Simulacion de clientes y transacciones historicas ---
NUMERO_CLIENTES_SIMULADOS = 150
NUMERO_TRANSACCIONES_HISTORICAS = 320
DIAS_HISTORICO = 180  # ventana de tiempo hacia atras para el historico

# --- Modulo SCM ---
UMBRAL_STOCK_BAJO_PORCENTAJE = 0.35

# --- Modulo CRM ---
UMBRAL_DIAS_INACTIVIDAD = 60

# --- Dashboard ---
# "D" = evolucion diaria, "W"
FRECUENCIA_DASHBOARD = "W"
