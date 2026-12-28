import logging

from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import servicios, supabase

log = logging.getLogger(__name__)


def _pagina(request, pestaña="current", reintento=None):
    hoy = timezone.localdate()
    siguiente = servicios.primer_dia_mes_siguiente(hoy)
    contexto = {"activa": pestaña, "reintento": reintento, "error_historial": False,
                "error_observaciones": False}
    try:
        sesiones = supabase.leer_todo("class_sessions", "session_date.asc,created_at.asc,id.asc")
    except supabase.ErrorBaseDatos:
        log.exception("No se pudieron leer las clases")
        sesiones, contexto["error_historial"] = [], True
    try:
        contexto["observaciones"] = supabase.leer_todo("observations", "created_at.desc,id.asc")
    except supabase.ErrorBaseDatos:
        log.exception("No se pudieron leer las observaciones")
        contexto["error_observaciones"] = True

    contexto["pestañas"] = [
        {"id": tag, "etiqueta": etiqueta, "fecha_inicial": fecha.isoformat(),
         **servicios.datos_de_pestaña(sesiones, servicios.clave_mes(fecha))}
        for tag, etiqueta, fecha in (("current", "Mes actual", hoy), ("next", "Mes siguiente", siguiente))
    ]
    contexto["seleccionada"] = contexto["pestañas"][pestaña == "next"]
    contexto["historial"] = servicios.historial(sesiones, servicios.clave_mes(hoy))
    return render(request, "clases/index.html", contexto)


def _volver(pestaña="current"):
    return redirect(reverse("inicio") + ("?tab=next" if pestaña == "next" else ""))


@require_GET
def inicio(request):
    return _pagina(request, "next" if request.GET.get("tab") == "next" else "current")


@require_POST
def registrar_clase(request):
    pestaña = "next" if request.POST.get("tab") == "next" else "current"
    try:
        fila = servicios.nueva_sesion(request.POST)
    except ValueError:
        messages.error(request, "Revisa los datos de la clase.")
        return _volver(pestaña)
    try:
        supabase.insertar("class_sessions", fila)
    except supabase.ErrorBaseDatos:
        log.exception("No se pudo guardar la clase")
        messages.error(request, "Error al guardar. Verifica tu conexión.")
        # Se reabre la ventana con lo escrito para no perderlo.
        return _pagina(request, pestaña, {"clase": fila})
    icono = "✅" if fila["status"] == "hecha" else "❌"
    messages.success(request, f"{icono} Clase {fila['class_number']} registrada como {fila['status']}")
    return _volver(pestaña)


@require_POST
def agregar_observacion(request):
    texto = request.POST.get("content", "").strip()
    if not texto or len(texto) > 300:
        messages.error(request, "La observación debe tener entre 1 y 300 caracteres.")
        return _volver()
    try:
        supabase.insertar("observations", {"content": texto, "is_completed": False})
    except supabase.ErrorBaseDatos:
        log.exception("No se pudo guardar la observación")
        messages.error(request, "Error al añadir observación.")
        return _pagina(request, reintento={"observacion": texto})
    messages.success(request, "✅ Observación añadida")
    return _volver()


@require_POST
def cambiar_observacion(request, id):
    try:
        supabase.actualizar("observations", id, {"is_completed": "completada" in request.POST})
    except supabase.ErrorBaseDatos:
        log.exception("No se pudo actualizar la observación")
        messages.error(request, "Error al actualizar estado.")
    return _volver()


@require_POST
def eliminar_observacion(request, id):
    try:
        supabase.borrar("observations", id)
    except supabase.ErrorBaseDatos:
        log.exception("No se pudo eliminar la observación")
        messages.error(request, "Error al eliminar.")
    else:
        messages.success(request, "🗑️ Observación eliminada")
    return _volver()
