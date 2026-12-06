"""Vuelve a armar el video más reciente con los mismos textos, imágenes y voz (sirve para probar subtítulos)."""
import json
from src import montaje
from src.util import CARPETA_SALIDA, cargar_config, cargar_env, duracion_audio

cargar_env()
cfg = cargar_config()
carpeta = sorted(c for c in CARPETA_SALIDA.iterdir() if (c / "produccion.json").exists())[-1]
d = json.loads((carpeta / "produccion.json").read_text(encoding="utf-8"))
n = len(d["guion"]["escenas"])
imgs = [carpeta / f"img_{i:02d}.png" for i in range(n)]
audios = [(carpeta / f"voz_{i:02d}.wav", duracion_audio(carpeta / f"voz_{i:02d}.wav")) for i in range(n)]
montaje.armar(d["guion"]["escenas"], imgs, audios, carpeta, cfg["video"])
print("\nListo:", carpeta / "final.mp4")
