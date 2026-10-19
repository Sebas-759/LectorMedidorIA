
import io
import re
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image
from pyzbar.pyzbar import decode
from paddleocr import PaddleOCR


# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Lector de medidores",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# --------------------------------------------------
# ESTILOS
# --------------------------------------------------

def cargar_css():
    ruta_css = Path(__file__).parent / "style.css"

    if ruta_css.exists():
        contenido_css = ruta_css.read_text(encoding="utf-8")
        st.markdown(
            f"<style>{contenido_css}</style>",
            unsafe_allow_html=True,
        )


# --------------------------------------------------
# MODELO OCR
# Se carga una vez y se reutiliza durante la sesión
# --------------------------------------------------

@st.cache_resource
def cargar_ocr():
    return PaddleOCR(
        lang="en",
        device="cpu",
    )


# --------------------------------------------------
# CARGA Y CONSERVACIÓN DE FOTOGRAFÍAS
# --------------------------------------------------

def capturar_imagen(titulo, clave):
    st.subheader(titulo)

    imagen = st.file_uploader(
        "Toma una foto o selecciona una imagen",
        type=["jpg", "jpeg", "png", "webp"],
        key=f"archivo_{clave}",
    )

    if imagen is not None:
        st.session_state[f"foto_{clave}"] = imagen.getvalue()

    datos_foto = st.session_state.get(f"foto_{clave}")

    if datos_foto is not None:
        foto = Image.open(io.BytesIO(datos_foto))

        st.image(
            foto,
            caption="Imagen seleccionada",
            width="stretch",
        )

        st.success("Imagen cargada correctamente.")

    return datos_foto


# --------------------------------------------------
# RECONOCIMIENTO DEL CÓDIGO DE BARRAS
# --------------------------------------------------

def reconocer_codigo(datos_foto):
    imagen = Image.open(
        io.BytesIO(datos_foto)
    ).convert("RGB")

    codigos = decode(imagen)

    if not codigos:
        return None

    # Conservamos el valor como texto para no perder ceros.
    return codigos[0].data.decode(
        "utf-8",
        errors="replace",
    )


# --------------------------------------------------
# RECONOCIMIENTO DE LA LECTURA DIGITAL
# --------------------------------------------------

def reconocer_lectura(datos_foto):
    imagen = Image.open(
        io.BytesIO(datos_foto)
    ).convert("RGB")

    # PaddleOCR puede procesar la imagen en memoria.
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

            # Aceptamos números enteros o decimales.
            # También admitimos coma decimal.
            numero = texto.replace(" ", "")

            if re.fullmatch(
                r"\d+(?:[.,]\d+)?",
                numero,
            ):
                candidatos.append(
                    (numero, confianza)
                )

    if not candidatos:
        return None, textos_detectados

    # Heurística inicial: priorizar el número con más
    # dígitos y después la mayor confianza OCR.
    lectura, confianza = max(
        candidatos,
        key=lambda candidato: (
            sum(c.isdigit() for c in candidato[0]),
            candidato[1],
        ),
    )

    return (lectura, confianza), textos_detectados


# --------------------------------------------------
# INTERFAZ PRINCIPAL
# --------------------------------------------------

cargar_css()

st.title("⚡ Lector de medidores")
st.caption("Reconocimiento de medidores eléctricos digitales")

st.info(
    "Paso 1: identifica el medidor. "
    "Paso 2: captura su lectura."
)

st.divider()

pestana = st.segmented_control(
    "Tipo de imagen",
    options=["Código del medidor", "Lectura"],
    default="Código del medidor",
    key="tipo_imagen",
    label_visibility="collapsed",
    width="stretch",
)

# --------------------------------------------------
# PESTAÑA 1: CÓDIGO DEL MEDIDOR
# --------------------------------------------------

if pestana == "Código del medidor":
    foto_codigo = capturar_imagen(
        "Código del medidor",
        "codigo",
    )

    if st.button(
        "Reconocer código de barras",
        disabled=foto_codigo is None,
        width="stretch",
    ):
        with st.spinner("Decodificando código de barras..."):
            try:
                codigo = reconocer_codigo(foto_codigo)
                st.session_state["resultado_codigo"] = codigo

            except Exception as error:
                st.session_state["error_codigo"] = str(error)
                st.session_state["resultado_codigo"] = None

            else:
                st.session_state.pop("error_codigo", None)

# --------------------------------------------------
# PESTAÑA 2: LECTURA DIGITAL
# --------------------------------------------------

else:
    foto_lectura = capturar_imagen(
        "Lectura digital",
        "lectura",
    )

    if st.button(
        "Reconocer lectura",
        disabled=foto_lectura is None,
        width="stretch",
    ):
        with st.spinner("Analizando pantalla digital..."):
            try:
                lectura, textos = reconocer_lectura(
                    foto_lectura
                )

                st.session_state["resultado_lectura"] = lectura
                st.session_state["textos_ocr"] = textos

            except Exception as error:
                st.session_state["error_lectura"] = str(error)
                st.session_state["resultado_lectura"] = None

            else:
                st.session_state.pop("error_lectura", None)


# --------------------------------------------------
# RESULTADOS
# --------------------------------------------------

st.divider()
st.subheader("Resultado")

codigo = st.session_state.get("resultado_codigo")
lectura = st.session_state.get("resultado_lectura")

if codigo is None:
    st.write("**Código del medidor:** pendiente")
else:
    st.write(f"**Código del medidor:** `{codigo}`")

if lectura is None:
    st.write("**Lectura en kWh:** pendiente")
else:
    valor, confianza = lectura
    st.write(f"**Lectura detectada:** `{valor} kWh`")
    st.caption(
        f"Confianza OCR: {confianza:.2%}. "
        "Verifica que corresponda a la lectura del medidor."
    )

# Errores de procesamiento

error_codigo = st.session_state.get("error_codigo")
if error_codigo:
    st.error(f"Error al leer el código: {error_codigo}")

error_lectura = st.session_state.get("error_lectura")
if error_lectura:
    st.error(f"Error al reconocer la lectura: {error_lectura}")

# Diagnóstico para ajustar el OCR durante el desarrollo

textos_ocr = st.session_state.get("textos_ocr", [])

if textos_ocr:
    with st.expander("Ver todos los textos detectados por OCR"):
        for texto, confianza in textos_ocr:
            st.write(f"{texto} — confianza: {confianza:.2%}")

st.caption(
    "Las imágenes se conservan en la sesión de Streamlit. "
    "Todavía no se guardan permanentemente ni en una base de datos."
)
