"""Único punto de contacto con la base de datos (API REST de Supabase)."""
import json
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings


class ErrorBaseDatos(Exception):
    pass


def _pedir(metodo, tabla, params, cuerpo=None):
    url = f"{settings.SUPABASE_URL}/rest/v1/{tabla}?{urlencode(params)}"
    peticion = Request(url, method=metodo, headers={
        "apikey": settings.SUPABASE_KEY,
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    })
    if cuerpo is not None:
        peticion.data = json.dumps(cuerpo).encode()
    try:
        with urlopen(peticion, timeout=15) as respuesta:
            texto = respuesta.read()
        return json.loads(texto) if texto else None
    except (OSError, HTTPException, ValueError) as error:
        raise ErrorBaseDatos(f"{metodo} {tabla}: {error}") from error


def leer_todo(tabla, orden):
    """Trae todas las filas por páginas (Supabase limita cada respuesta)."""
    filas = []
    while True:
        pagina = _pedir("GET", tabla, {"select": "*", "order": orden, "limit": 1000, "offset": len(filas)})
        if not pagina:
            return filas
        filas += pagina


def insertar(tabla, fila):
    _pedir("POST", tabla, {}, fila)


def actualizar(tabla, id, cambios):
    _pedir("PATCH", tabla, {"id": f"eq.{id}"}, cambios)


def borrar(tabla, id):
    _pedir("DELETE", tabla, {"id": f"eq.{id}"})
