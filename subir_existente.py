"""Sube a YouTube un video que YA está hecho (por ejemplo el episodio 1 que aprobaste) y lo marca como publicado.
Uso:  python subir_existente.py  carpeta  [--no-listado]"""
import json
import sys

from src import estado, youtube
from src.util import CARPETA_SALIDA, cargar_config, cargar_env

carpeta = CARPETA_SALIDA / sys.argv[1]
cargar_env()
cfg = cargar_config()
if "--no-listado" in sys.argv:
    cfg["youtube"]["privacidad"] = "unlisted"
d = json.loads((carpeta / "produccion.json").read_text(encoding="utf-8"))
video_id = youtube.subir(carpeta / "final.mp4", d["metadata"], cfg["youtube"])
estado.registrar(d["leyenda"]["nombre"], d["metadata"]["titulo"], "publicado", carpeta.name, video_id,
                 formato=d.get("formato", {}).get("nombre", ""))
print("\nPublicado:", f"https://youtube.com/shorts/{video_id}")
