from fastapi import FastAPI, File, UploadFile, Form
from typing import Annotated, List
import json
import shutil
from pathlib import Path

app = FastAPI()

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

metadata_example = {
    "file_123": "documents/contract.pdf",
    "file_456": "images/photo.jpg",
}


@app.post(
    "/endpoint_b",
    summary="Recibir y guardar archivos",
)
async def upload_files(
    files: Annotated[
        List[UploadFile],
        File(description="Archivos a guardar (filename = file_id)"),
    ],
    metadata: Annotated[
        str,
        Form(
            description='JSON dict: {"file_id": "path/to/file"}',
            example=json.dumps(metadata_example),
        ),
    ],
):
    """
    Guarda archivos en data/ usando el path del metadata.
    """
    # Limpiar data/ antes de guardar
    print(f"DATA_DIR exists: {DATA_DIR.exists()}")
    print(f"DATA_DIR: {DATA_DIR}")
    if DATA_DIR.exists():
        print(f"Borrando: {DATA_DIR}")
        shutil.rmtree(DATA_DIR)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"data/ limpiado y recreado")

    metadata_dict = json.loads(metadata)

    results = []
    CHUNK_SIZE = 1024 * 1024  # 1MB

    for file in files:
        file_id = file.filename
        target_path = metadata_dict.get(file_id)

        if not target_path:
            results.append({"file_id": file_id, "status": "path not found"})
            continue

        full_path = DATA_DIR / target_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        # Streaming: leer y escribir en chunks
        with open(full_path, "wb") as f:
            while chunk := await file.read(CHUNK_SIZE):
                f.write(chunk)

        results.append({"file_id": file_id, "path": str(full_path), "status": "saved"})

    return {"status": "success", "files": results}


@app.get("/test")
async def test():
    return {"status": "success", "message": "Endpoint B working"}
