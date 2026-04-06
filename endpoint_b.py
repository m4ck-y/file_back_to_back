from fastapi import FastAPI, File, UploadFile, Form
from typing import Annotated, List
import json
from pathlib import Path

app = FastAPI()

metadata_example = [
    {"name": "file1.pdf", "path": "documents/file1.pdf"},
    {"name": "file2.jpg", "path": "images/file2.jpg"},
]


@app.post(
    "/endpoint_b",
    summary="Recibir y guardar archivos",
    description="Recibe un array de archivos y un JSON con metadata (name y path), luego guarda los archivos en la carpeta uploads",
)
async def upload_files(
    files: Annotated[
        List[UploadFile],
        File(description="Array de archivos a guardar"),
    ],
    metadata: Annotated[
        str,
        Form(
            description='JSON array con [{"name": "filename", "path": "ruta/archivo"}]',
            example=json.dumps(metadata_example),
        ),
    ],
):
    """
    Recibe archivos y metadata, luego guarda los archivos en la carpeta uploads.

    ## Parámetros

    - **files**: Lista de archivos (PDF, imágenes, etc.)
    - **metadata**: JSON array con la estructura:

    ```json
    [
        {"name": "file1.pdf", "path": "documents/file1.pdf"},
        {"name": "file2.jpg", "path": "images/file2.jpg"}
    ]
    ```

    ## Respuesta

    Retorna lista de archivos guardados con su nombre, path y estado.
    """
    metadata_list = json.loads(metadata)

    results = []

    for file, meta in zip(files, metadata_list):
        file_name = meta.get("name", file.filename)

        uploads_dir = Path("uploads")
        uploads_dir.mkdir(exist_ok=True)

        full_path = uploads_dir / file_name

        content = await file.read()
        with open(full_path, "wb") as f:
            f.write(content)

        results.append({"name": file_name, "path": str(full_path), "status": "saved"})

    return {"status": "success", "files": results}


@app.get("/test")
async def endpoint_b():
    """Endpoint de prueba para verificar que el servicio está activo"""
    return {"status": "success", "message": "Endpoint B working"}
