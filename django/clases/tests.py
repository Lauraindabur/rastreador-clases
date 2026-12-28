from datetime import date
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from . import acceso, servicios, supabase

HOY = date(2026, 12, 28)


def sesion(numero, estado, fecha, razon=None):
    return {"class_number": numero, "status": estado, "reason": razon,
            "session_date": fecha, "month_year": fecha[:7]}


@patch("django.utils.timezone.localdate", return_value=HOY)
class VistasTests(SimpleTestCase):
    """La base de datos siempre está simulada: las pruebas nunca tocan Supabase."""

    def leer(self, tabla, orden):
        if tabla == "observations":
            return [{"id": "ddf76088-cec4-42a5-964f-4786e0e2c570", "content": "<script>x</script>",
                     "is_completed": False}]
        return [sesion(1, "hecha", "2026-12-01"), sesion(1, "cancelada", "2026-12-02", "lluvia")]

    def test_muestra_historial_y_escapa_html(self, _):
        with patch.object(supabase, "leer_todo", self.leer):
            r = self.client.get("/")
        self.assertContains(r, "Diciembre 2026")
        self.assertContains(r, "Enero 2027")
        self.assertContains(r, "lluvia")
        self.assertContains(r, "&lt;script&gt;x&lt;/script&gt;")
        self.assertNotContains(r, "<script>x</script>")
        self.assertEqual(r.context["seleccionada"]["total"], 2)
        self.assertEqual(r.context["seleccionada"]["clases"][0]["estado"], "cancelada")

    def test_guarda_la_clase_con_el_mes_de_su_fecha(self, _):
        with patch.object(supabase, "insertar") as insertar:
            r = self.client.post("/clases/", {"class_number": "3", "status": "hecha", "reason": "sobra",
                                              "session_date": "2027-01-05", "tab": "next"})
        self.assertRedirects(r, "/?tab=next", fetch_redirect_response=False)
        insertar.assert_called_once_with("class_sessions", sesion(3, "hecha", "2027-01-05"))

    def test_datos_invalidos_no_se_guardan(self, _):
        buenos = {"class_number": "3", "status": "hecha", "session_date": "2026-12-05"}
        for cambio in ({"class_number": "13"}, {"status": "otra"}, {"session_date": ""},
                       {"reason": "x" * 301}):
            with patch.object(supabase, "insertar") as insertar:
                self.client.post("/clases/", {**buenos, **cambio})
            insertar.assert_not_called()

    def test_si_falla_la_base_conserva_lo_escrito(self, _):
        error = supabase.ErrorBaseDatos("caída")
        with patch.object(supabase, "insertar", side_effect=error), \
             patch.object(supabase, "leer_todo", side_effect=error), \
             self.assertLogs("clases.views", "ERROR"):
            r = self.client.post("/clases/", {"class_number": "3", "status": "cancelada",
                                              "reason": "enfermedad", "session_date": "2026-12-05"})
        self.assertContains(r, "Error al guardar")
        self.assertContains(r, "Error al cargar el historial")
        self.assertEqual(r.context["reintento"]["clase"]["reason"], "enfermedad")

    def test_observaciones_y_get_no_modifica(self, _):
        url = "/observaciones/ddf76088-cec4-42a5-964f-4786e0e2c570/"
        with patch.object(supabase, "actualizar") as actualizar, patch.object(supabase, "borrar") as borrar:
            self.assertEqual(self.client.get(url + "eliminar/").status_code, 405)
            borrar.assert_not_called()
            self.client.post(url + "estado/", {"completada": "on"})
            self.client.post(url + "eliminar/")
        self.assertEqual(actualizar.call_args.args[2], {"is_completed": True})
        borrar.assert_called_once()


class LecturaTests(SimpleTestCase):
    def test_lee_todas_las_paginas(self):
        with patch.object(supabase, "_pedir", side_effect=[[1, 2], [3], []]) as pedir:
            self.assertEqual(supabase.leer_todo("t", "id"), [1, 2, 3])
        self.assertEqual(pedir.call_args.args[2]["offset"], 3)

    def test_diciembre_pasa_a_enero(self):
        self.assertEqual(servicios.primer_dia_mes_siguiente(HOY), date(2027, 1, 1))


@override_settings(CONTRASENA="clave-ñ-123")
class AccesoTests(SimpleTestCase):
    def setUp(self):
        acceso.fallos.clear()

    def test_sin_contrasena_no_se_ve_ni_se_cambia_nada(self):
        with patch.object(supabase, "leer_todo") as leer, patch.object(supabase, "insertar") as insertar:
            self.assertRedirects(self.client.get("/"), "/entrar/", fetch_redirect_response=False)
            self.client.post("/clases/", {"class_number": "1", "status": "hecha",
                                          "session_date": "2026-12-01"})
        leer.assert_not_called()
        insertar.assert_not_called()

    def test_entra_con_la_correcta_y_cambiarla_cierra_la_sesion(self):
        self.assertContains(self.client.post("/entrar/", {"password": "mala"}), "incorrecta")
        self.client.post("/entrar/", {"password": "clave-ñ-123"})
        with patch.object(supabase, "leer_todo", return_value=[]):
            self.assertEqual(self.client.get("/").status_code, 200)
        with self.settings(CONTRASENA="otra"):
            self.assertEqual(self.client.get("/").status_code, 302)

    def test_bloquea_tras_muchos_fallos(self):
        for _ in range(acceso.MAX_FALLOS):
            self.client.post("/entrar/", {"password": "mala"})
        r = self.client.post("/entrar/", {"password": "clave-ñ-123"})
        self.assertContains(r, "Demasiados intentos")
