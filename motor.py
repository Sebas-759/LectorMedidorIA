import io
import re
import cv2
from functools import lru_cache

import numpy as np
from PIL import Image
from pyzbar.pyzbar import decode
from paddleocr import PaddleOCR

# --------------------------------------------------
# MODELO OCR
# Se carga una sola vez y se reutiliza
# --------------------------------------------------

@lru_cache(maxsize=1)
def cargar_ocr():
    return PaddleOCR(
        lang="en",
        device="cpu",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
    )


# --------------------------------------------------
# PREPARACIÓN DE IMÁGENES
# --------------------------------------------------

def abrir_imagen(datos_foto):
    return Image.open(
        io.BytesIO(datos_foto)
    ).convert("RGB")


# --------------------------------------------------
# RECONOCIMIENTO DEL CÓDIGO DE BARRAS
# --------------------------------------------------

def reconocer_codigo(datos_foto):
    imagen = abrir_imagen(datos_foto)

    codigos = decode(imagen)

    if not codigos:
        return None

    return codigos[0].data.decode(
        "utf-8",
        errors="replace",
    )


# --------------------------------------------------
# RECONOCIMIENTO DE LA LECTURA DIGITAL
# --------------------------------------------------

def reconocer_lectura(datos_foto):
    imagen = abrir_imagen(datos_foto)

    # Convertir imagen a un arreglo NumPy
    imagen_array = np.array(imagen)

    ocr = cargar_ocr()
    resultados = ocr.predict(imagen_array)

    textos_detectados = []
    candidatos = []

    for resultado in resultados:
        datos = resultado.json

        if callable(datos):
            datos = datos()

        if isinstance(datos, dict):
            datos = datos.get("res", datos)

        if not isinstance(datos, dict):
            continue

        textos = datos.get("rec_texts", [])
        confianzas = datos.get("rec_scores", [])

        for i, texto in enumerate(textos):
            texto = texto.strip()

            if not texto:
                continue

            confianza = (
                float(confianzas[i])
                if i < len(confianzas)
                else 0.0
            )

            textos_detectados.append(
                (texto, confianza)
            )

            numero = texto.replace(" ", "")

            if re.fullmatch(
                r"\d+(?:[.,]\d+)?",
                numero,
            ):
                candidatos.append(
                    (numero, confianza)
                )
    
    print("\n========== DIAGNÓSTICO OCR ==========")
    print("Textos detectados:", textos_detectados)
    print("Candidatos numéricos:", candidatos)
    print("====================================\n")

    if not candidatos:
        return None, textos_detectados

    lectura, confianza = max(
        candidatos,
        key=lambda candidato: (
            sum(c.isdigit() for c in candidato[0]),
            candidato[1],
        ),
    )

    return (lectura, confianza), textos_detectados
