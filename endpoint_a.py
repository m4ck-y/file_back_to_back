from fastapi import FastAPI, File, UploadFile, Form
from typing import Annotated, List
import httpx
import json

app = FastAPI()

metadata_example = [
    {"name": "file1.pdf", "path": "documents/file1.pdf"},
    {"name": "file2.jpg", "path": "images/file2.jpg"},
]


@app.post(
    "/endpoint_a",
    summary="Subir archivos a endpoint B",
    description="Recibe un array de archivos y un JSON con metadata (name y path), luego reenvía al endpoint B",
)
async def upload_files(
    files: Annotated[
        List[UploadFile],
        File(description="Array de archivos a subir"),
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
    Recibe archivos y metadata, reenvía al endpoint B.

    ## Parámetros

    - **files**: Lista de archivos (PDF, imágenes, etc.)
    - **metadata**: JSON array con la estructura:

    ```json
    [
        {"name": "file1.pdf", "path": "documents/file1.pdf"},
        {"name": "file2.jpg", "path": "images/file2.jpg"}
    ]
    ```
    """
    metadata_list = json.loads(metadata)

    async with httpx.AsyncClient() as client:
        files_data = []
        for file in files:
            content = await file.read()
            files_data.append(("files", (file.filename, content)))

        response = await client.post(
            "http://localhost:8001/endpoint_b",
            files=files_data,
            data={"metadata": metadata},
        )

        return response.json()


@app.get("/test")
async def endpoint_a():
    """Endpoint de prueba para verificar conexión con endpoint B"""
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8001/test")
        return response.json()
