
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from motor import reconocer_codigo, reconocer_lectura

app = FastAPI(
    title="Lector de Medidores API",
    description="API para reconocimiento de códigos de barras y lecturas kWh",
    version="1.0.0",
)

# Permitir solicitudes desde la aplicación Android.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def inicio():
    return {
        "estado": "online",
        "mensaje": "Servidor del Lector de Medidores funcionando"
    }


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.post("/reconocer-codigo")
async def endpoint_reconocer_codigo(
    imagen: UploadFile = File(...)
):
    try:
        datos = await imagen.read()

        if not datos:
            raise HTTPException(
                status_code=400,
                detail="La imagen está vacía"
            )

        codigo = reconocer_codigo(datos)

        return {
            "codigo": codigo,
            "encontrado": codigo is not None
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error al reconocer el código: {str(error)}"
        )


@app.post("/reconocer-lectura")
async def endpoint_reconocer_lectura(
    imagen: UploadFile = File(...)
):
    try:
        datos = await imagen.read()

        if not datos:
            raise HTTPException(
                status_code=400,
                detail="La imagen está vacía"
            )

        lectura, textos = reconocer_lectura(datos)

        return {
            "lectura": lectura[0] if lectura else None,
            "confianza": lectura[1] if lectura else None,
            "textos_detectados": [
                {
                    "texto": texto,
                    "confianza": confianza
                }
                for texto, confianza in textos
            ],
            "encontrado": lectura is not None
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error al reconocer la lectura: {str(error)}"
        )
