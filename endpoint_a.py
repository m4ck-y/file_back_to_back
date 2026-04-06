from fastapi import FastAPI, File, UploadFile, Form
from typing import Annotated, List, Optional
import httpx
import json

from utils.metadata import generate_metadata

app = FastAPI()


@app.post(
    "/endpoint_a",
    summary="Subir archivos a endpoint B",
)
async def upload_files(
    files: Annotated[
        List[UploadFile],
        File(description="Archivos a subir"),
    ],
    metadata: Annotated[
        Optional[str],
        Form(
            description='JSON dict: {"file_id": "path/to/file"}. Si es None, se genera auto.'
        ),
    ] = None,
):
    """
    Recibe archivos y metadata, reenvía al endpoint B.

    - Si metadata es None: se genera automáticamente
    - file_id = uuid + extensión
    - path = aleatorio (uploads/{file_id})

    El cliente puede enviar metadata propio si necesita paths específicos.
    """
    # Si no hay metadata, generar automáticamente
    if not metadata or not metadata.strip():
        metadata_dict = generate_metadata(files)
        file_ids = list(metadata_dict.keys())
        metadata = json.dumps(metadata_dict)
    else:
        metadata_dict = json.loads(metadata)
        file_ids = list(metadata_dict.keys())

    # Reenviar a endpoint_b
    async with httpx.AsyncClient() as client:
        files_data = []
        for i, file in enumerate(files):
            # El filename del archivo DEBE ser el file_id (generado o del metadata)
            new_filename = file_ids[i]
            files_data.append(("files", (new_filename, file.file)))

        response = await client.post(
            "http://localhost:8001/endpoint_b",
            files=files_data,
            data={"metadata": metadata},
        )

        return response.json()


@app.get("/test")
async def test():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8001/test")
        return response.json()
