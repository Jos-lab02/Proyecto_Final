class Propiedad:

    def __init__(self, id_propiedad, id_original, tipo, precio, sqfeet, beds, baths,
                 region, estado_ubicacion, lat, longitud, admite_gatos, admite_perros,
                 amueblada, opciones_lavanderia, opciones_parqueo, disponible=True):
        self.id_propiedad = id_propiedad
        self.id_original = id_original
        self.tipo = tipo
        self.precio = float(precio)
        self.sqfeet = float(sqfeet)
        self.beds = beds
        self.baths = baths
        self.region = region
        self.estado_ubicacion = estado_ubicacion
        self.lat = lat
        self.longitud = longitud
        self.admite_gatos = bool(admite_gatos)
        self.admite_perros = bool(admite_perros)
        self.amueblada = bool(amueblada)
        self.opciones_lavanderia = opciones_lavanderia
        self.opciones_parqueo = opciones_parqueo
        self.disponible = disponible

    def marcar_como_arrendada(self):
        self.disponible = False

    def to_dict(self):
        return {
            "id_propiedad": self.id_propiedad,
            "id_original": self.id_original,
            "tipo": self.tipo,
            "precio": self.precio,
            "sqfeet": self.sqfeet,
            "beds": self.beds,
            "baths": self.baths,
            "region": self.region,
            "estado_ubicacion": self.estado_ubicacion,
            "lat": self.lat,
            "longitud": self.longitud,
            "admite_gatos": self.admite_gatos,
            "admite_perros": self.admite_perros,
            "amueblada": self.amueblada,
            "opciones_lavanderia": self.opciones_lavanderia,
            "opciones_parqueo": self.opciones_parqueo,
            "disponible": self.disponible,
        }

    def __str__(self):
        estado = "disponible" if self.disponible else "arrendada"
        return (f"[{self.id_propiedad}] {self.tipo} en {self.region} "
                f"({str(self.estado_ubicacion).upper()}) - ${self.precio:,.0f}/mes [{estado}]")


class Cliente:

    ESTADO_ACTIVO = "ACTIVO"
    ESTADO_EN_RIESGO = "EN_RIESGO_DESERCION"

    def __init__(self, id_cliente, nombre, email, fecha_registro):
        self.id_cliente = id_cliente
        self.nombre = nombre
        self.email = email
        self.fecha_registro = fecha_registro
        self.fecha_ultima_transaccion = None
        self.estado = Cliente.ESTADO_ACTIVO

    def dias_inactivo(self, fecha_referencia):
        """Dias transcurridos desde su ultima transaccion, respecto a fecha_referencia."""
        fecha_base = self.fecha_ultima_transaccion or self.fecha_registro
        return (fecha_referencia - fecha_base).days

    def to_dict(self):
        return {
            "id_cliente": self.id_cliente,
            "nombre": self.nombre,
            "email": self.email,
            "fecha_registro": self.fecha_registro,
            "fecha_ultima_transaccion": self.fecha_ultima_transaccion,
            "estado": self.estado,
        }

    def __str__(self):
        return f"[{self.id_cliente}] {self.nombre} ({self.estado})"


class Transaccion:

    def __init__(self, id_transaccion, id_cliente, id_propiedad, tipo_propiedad, fecha, monto):
        self.id_transaccion = id_transaccion
        self.id_cliente = id_cliente
        self.id_propiedad = id_propiedad
        self.tipo_propiedad = tipo_propiedad
        self.fecha = fecha
        self.monto = float(monto)

    def to_dict(self):
        return {
            "id_transaccion": self.id_transaccion,
            "id_cliente": self.id_cliente,
            "id_propiedad": self.id_propiedad,
            "tipo_propiedad": self.tipo_propiedad,
            "fecha": self.fecha,
            "monto": self.monto,
        }

    def __str__(self):
        return (f"[{self.id_transaccion}] Cliente {self.id_cliente} - "
                f"Propiedad {self.id_propiedad} - ${self.monto:,.2f} - {self.fecha}")
