"""Corrige una palabra en un video ya hecho, SIN cambiar imágenes ni el resto de la voz.
Vuelve a grabar con la misma voz de Gemini solo las escenas donde cambia la palabra.
Uso:  python corregir_palabra.py  carpeta  palabra_vieja  palabra_nueva
Ej.:  python corregir_palabra.py 20261116_1050_en-el-principio-la-creacion crió creó"""
import json
import shutil
import sys

from src import gemini, montaje
from src.util import CARPETA_SALIDA, cargar_config, cargar_env, correr, duracion_audio, ffmpeg_bin

carpeta_nombre = sys.argv[1]
vieja, nueva = (sys.argv[2], sys.argv[3]) if len(sys.argv) >= 4 else ("cri\u00f3", "cre\u00f3")  # crió -> creó
cargar_env()
cfg = cargar_config()
carpeta = CARPETA_SALIDA / carpeta_nombre
ruta = carpeta / "produccion.json"
d = json.loads(ruta.read_text(encoding="utf-8"))
cambiadas = [i for i, e in enumerate(d["guion"]["escenas"]) if vieja in e["texto"]]
if not cambiadas:
    sys.exit(f"No encontré '{vieja}' en ninguna escena.")
if not (carpeta / "produccion_antes_de_corregir.json").exists():
    shutil.copy(ruta, carpeta / "produccion_antes_de_corregir.json")

cv = cfg["voz"]
for i in cambiadas:
    texto = d["guion"]["escenas"][i]["texto"].replace(vieja, nueva)
    d["guion"]["escenas"][i]["texto"] = texto
    print(f"Grabando de nuevo la escena {i + 1} con la voz de Gemini...")
    try:
        datos = gemini.voz(cv["gemini_modelo"], cv["gemini_voz"], cv.get("gemini_estilo", ""), texto)
    except Exception as e:
        sys.exit("\nNo pude usar la voz de Gemini ahora (límite diario gratuito agotado).\n"
                 "NO se cambió nada. Volvé a correr este archivo mañana después de las 6 de la mañana.\n"
                 f"Detalle: {str(e)[:150]}")
    original = carpeta / f"voz_{i:02d}_original"
    original.write_bytes(datos)
    wav = carpeta / f"voz_{i:02d}.wav"
    shutil.copy(wav, carpeta / f"voz_{i:02d}_vieja.wav")
    vel = float(cv.get("velocidad", 1.0) or 1.0)
    filtro = (f"atempo={vel}," if abs(vel - 1.0) > 0.01 else "") + "apad=pad_dur=0.35"
    correr([ffmpeg_bin(), "-y", "-i", str(original), "-af", filtro, "-ar", "44100", "-ac", "2", str(wav)])

# también en la ficha y la descripción de YouTube
for k in ("versiculo_clave",):
    if isinstance(d.get("ficha", {}).get(k), str):
        d["ficha"][k] = d["ficha"][k].replace(vieja, nueva)
m = d["metadata"]
m["descripcion"] = m["descripcion"].replace(vieja, nueva).replace(
    "Texto bíblico: Reina-Valera 1909.", "Texto bíblico basado en Reina-Valera 1909, con ortografía actualizada.")
ruta.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

n = len(d["guion"]["escenas"])
imgs = [carpeta / f"img_{i:02d}.png" for i in range(n)]
audios = [(carpeta / f"voz_{i:02d}.wav", duracion_audio(carpeta / f"voz_{i:02d}.wav")) for i in range(n)]
montaje.armar(d["guion"]["escenas"], imgs, audios, carpeta, cfg["video"])
print("\nListo:", carpeta / "final.mp4")
