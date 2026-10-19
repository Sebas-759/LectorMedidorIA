from pathlib import Path
from paddleocr import PaddleOCR

# Ruta de la imagen de prueba
CARPETA_PROYECTO = Path(__file__).resolve().parent
RUTA_IMAGEN = CARPETA_PROYECTO / "medidor.jpg"


def reconocer_texto(ruta_imagen: Path) -> None:
    if not ruta_imagen.exists():
        print(f"No se encontró la imagen: {ruta_imagen}")
        print("Coloca medidor.jpg en la carpeta del proyecto.")
        return

    print("Cargando modelo OCR...")

    ocr = PaddleOCR(
        lang="en",
        device="cpu",
    )

    print("Procesando imagen...")

    resultados = ocr.predict(str(ruta_imagen))

    print("\n--- TEXTOS DETECTADOS ---")

    encontrados = False

    for resultado in resultados:
        datos = resultado.json

        if callable(datos):
            datos = datos()

        if isinstance(datos, dict):
            datos = datos.get("res", datos)

        if not isinstance(datos, dict):
            continue

        textos = datos.get("rec_texts", [])

        for texto in textos:
            texto = texto.strip()

            if texto:
                print(texto)
                encontrados = True

    if not encontrados:
        print("No se detectó texto.")

    print("\nPrueba finalizada.")


if __name__ == "__main__":
    reconocer_texto(RUTA_IMAGEN)
