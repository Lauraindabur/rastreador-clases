from django.urls import path

from clases import acceso, views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("entrar/", acceso.entrar, name="entrar"),
    path("clases/", views.registrar_clase, name="registrar_clase"),
    path("observaciones/", views.agregar_observacion, name="agregar_observacion"),
    path("observaciones/<uuid:id>/estado/", views.cambiar_observacion, name="cambiar_observacion"),
    path("observaciones/<uuid:id>/eliminar/", views.eliminar_observacion, name="eliminar_observacion"),
]
