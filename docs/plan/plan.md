# Plan: Stream + Guardar en data/

## Idea actualizada

El metadata es un dict donde la key es el `file_id` y el value es el `path` destino:
```json
{
  "file_123": "documents/contract.pdf",
  "file_456": "images/photo.jpg"
}
```

Cuando llega un archivo con `filename="file_123"`, se busca en el dict y se guarda en `data/documents/contract.pdf`.

## Importante:Sobre el orden de llegada

Como se descubrió en `docs/investigations/formdata_order_stream.md`:
- **httpx** envía data primero, luego files
- **FastAPI** recibe todo junto (no hay streaming real)

Esto significa que **no hay ganancia real de streaming** en este caso, pero igual podemos optimizar el mapeo.

## Cambios en endpoint_a

```python
# El filename del archivo es el file_id
files_data = []
for file in files:
    files_data.append(("files", (file.filename, file.file)))  # filename = file_id

response = await client.post(
    "http://localhost:8001/endpoint_b",
    files=files_data,
    data={"metadata": json.dumps(metadata_dict)},
)
```

## Cambios en endpoint_b

```python
metadata_dict = json.loads(metadata)  # {"file_123": "docs/file.pdf", ...}

results = []
for file in files:
    file_id = file.filename  # "file_123"
    target_path = metadata_dict.get(file_id)  # "documents/file.pdf"
    
    if not target_path:
        results.append({"file": file_id, "status": "path not found"})
        continue
    
    full_path = Path("data") / target_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    
    content = await file.read()
    with open(full_path, "wb") as f:
        f.write(content)
    
    results.append({"file": file_id, "path": str(full_path), "status": "saved"})

return {"status": "success", "files": results}
```

## Resultado

- `file_123` → `data/documents/contract.pdf`
- `file_456` → `data/images/photo.jpg`

Simula S3 con estructura de directorios.