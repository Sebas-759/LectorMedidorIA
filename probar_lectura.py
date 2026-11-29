from pathlib import Path
from motor import reconocer_lectura

ruta = Path("lectura_recortada.jpeg")

with open(ruta, "rb") as archivo:
    datos = archivo.read()

lectura, textos = reconocer_lectura(datos)

print("\nRESULTADO FINAL:", lectura)
print("TEXTOS DETECTADOS:", textos)
