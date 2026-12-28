import json

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from clases import supabase


class Command(BaseCommand):
    help = "Guarda una copia de las dos tablas en respaldos/"

    def handle(self, *args, **options):
        # Primero se lee todo: si algo falla, no queda una copia a medias.
        tablas = {t: supabase.leer_todo(t, "created_at.asc,id.asc")
                  for t in ("class_sessions", "observations")}
        carpeta = settings.BASE_DIR / "respaldos"
        carpeta.mkdir(exist_ok=True)
        archivo = carpeta / f"respaldo-{timezone.localtime():%Y%m%d-%H%M%S}.json"
        archivo.write_text(json.dumps(tablas, ensure_ascii=False, indent=2), encoding="utf-8")
        total = ", ".join(f"{t}: {len(filas)}" for t, filas in tablas.items())
        self.stdout.write(f"Copia guardada en {archivo} ({total})")
