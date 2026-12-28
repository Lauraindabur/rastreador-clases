"""Acceso con una sola contraseña, sin usuarios ni registro."""
import time

from django.conf import settings
from django.shortcuts import redirect, render
from django.utils.crypto import constant_time_compare
from django.views.decorators.http import require_http_methods

COOKIE = "acceso"
DURACION = 60 * 60 * 24 * 180  # 180 días sin volver a escribirla en el mismo celular
MAX_FALLOS, VENTANA = 10, 300
# shortcut: contador en memoria y común para todos (un solo proceso); si molestan con
# intentos, pasar a un límite por dirección IP.
fallos = []


def _autorizado(request):
    # La firma depende de la contraseña: al cambiarla se cierran las sesiones abiertas.
    return request.get_signed_cookie(COOKIE, default=None, salt=settings.CONTRASENA,
                                     max_age=DURACION) == "ok"


def exigir_contrasena(get_response):
    def middleware(request):
        if settings.CONTRASENA and request.path != "/entrar/" and not _autorizado(request):
            return redirect("entrar")
        return get_response(request)
    return middleware


@require_http_methods(["GET", "POST"])
def entrar(request):
    error = ""
    if request.method == "POST":
        ahora = time.monotonic()
        fallos[:] = [t for t in fallos if ahora - t < VENTANA]
        if len(fallos) >= MAX_FALLOS:
            error = "Demasiados intentos. Espera 5 minutos."
        elif constant_time_compare(request.POST.get("password", ""), settings.CONTRASENA):
            respuesta = redirect("inicio")
            respuesta.set_signed_cookie(COOKIE, "ok", salt=settings.CONTRASENA, max_age=DURACION,
                                        httponly=True, samesite="Lax", secure=not settings.DEBUG)
            return respuesta
        else:
            fallos.append(ahora)
            error = "Contraseña incorrecta."
    return render(request, "clases/entrar.html", {"error": error})
