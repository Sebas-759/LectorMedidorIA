from pathlib import Path
from PIL import Image
from pyzbar.pyzbar import decode

CARPETA_PROYECTO = Path(__file__).resolve().parent
RUTA_IMAGEN = CARPETA_PROYECTO / "codigo_medidor.jpg"


def reconocer_codigo_barras(ruta_imagen: Path) -> None:
    if not ruta_imagen.exists():
        print(f"No se encontró la imagen: {ruta_imagen}")
        print("Coloca codigo_medidor.jpg en la carpeta del proyecto.")
        return

    imagen = Image.open(ruta_imagen).convert("RGB")

    print("Buscando códigos de barras...")

    resultados = decode(imagen)

    if not resultados:
        print("No se detectó ningún código de barras.")
        print("Prueba con una foto más cercana, enfocada y bien iluminada.")
        return

    print("\n--- CÓDIGOS DETECTADOS ---")

    for i, codigo in enumerate(resultados, start=1):
        valor = codigo.data.decode("utf-8", errors="replace")

        print(f"Código {i}: {valor}")
        print(f"Formato: {codigo.type}")

    print("\nPrueba finalizada.")


if __name__ == "__main__":
    reconocer_codigo_barras(RUTA_IMAGEN)
