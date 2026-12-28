"""Reglas de la app: meses, contadores e historial. No habla con la base de datos."""
from datetime import date

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
NUMEROS_DE_CLASE = range(1, 13)
ESTADOS = ("hecha", "cancelada")


def clave_mes(fecha):
    return f"{fecha.year:04d}-{fecha.month:02d}"


def primer_dia_mes_siguiente(hoy):
    return date(hoy.year + hoy.month // 12, hoy.month % 12 + 1, 1)


def nombre_mes(clave):
    año, mes = clave.split("-")
    return f"{MESES[int(mes) - 1]} {año}"


def nombre_fecha(iso):
    if not iso:
        return ""
    fecha = date.fromisoformat(iso)
    return f"{DIAS[fecha.weekday()]}, {fecha.day} de {MESES[fecha.month - 1].lower()}"


def resumen(sesiones):
    return {
        "total": len(sesiones),
        "hechas": sum(s["status"] == "hecha" for s in sesiones),
        "canceladas": sum(s["status"] == "cancelada" for s in sesiones),
    }


def datos_de_pestaña(sesiones, clave):
    """Sesiones ordenadas de la más antigua a la más nueva: la última define el color."""
    del_mes = [s for s in sesiones if s["month_year"] == clave]
    estado = {s["class_number"]: s["status"] for s in del_mes}
    return {
        "nombre": nombre_mes(clave),
        "clases": [{"numero": n, "estado": estado.get(n)} for n in NUMEROS_DE_CLASE],
        **resumen(del_mes),
    }


def historial(sesiones, clave_actual):
    meses = {}
    for sesion in reversed(sesiones):
        meses.setdefault(sesion["month_year"], []).append(
            {**sesion, "fecha": nombre_fecha(sesion["session_date"])})
    return [
        {"nombre": nombre_mes(clave), "es_actual": clave == clave_actual,
         "sesiones": meses[clave], **resumen(meses[clave])}
        for clave in sorted(meses, reverse=True)
    ]


def nueva_sesion(datos):
    """Valida el formulario y devuelve la fila a guardar, o lanza ValueError."""
    numero = int(datos.get("class_number", ""))
    estado = datos.get("status")
    razon = datos.get("reason", "").strip().replace("\r\n", "\n")
    fecha = date.fromisoformat(datos.get("session_date", ""))
    if numero not in NUMEROS_DE_CLASE or estado not in ESTADOS or len(razon) > 300:
        raise ValueError("Datos de clase no válidos")
    return {
        "class_number": numero,
        "status": estado,
        "reason": (razon or None) if estado == "cancelada" else None,
        "session_date": fecha.isoformat(),
        "month_year": clave_mes(fecha),
    }
