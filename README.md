# Objetivo

Crear dos endpoints que se comuniquen entre sí para subir múltiples archivos.

## Estructura

El endpoint recibe:
- Array de archivos (FormData)
- Array de JSON con la siguiente estructura:
```json
[
    {
        "name": "file1.pdf",
        "path": "path/to/file1.pdf"
    },
    {
        "name": "file2.jpg",
        "path": "path/folder2/file2.jpg"
    }
]
```

## Comandos

```bash
# Endpoint A (puerto 8000)
uv run uvicorn endpoint_a:app --reload

# Endpoint B (puerto 8001)
uv run uvicorn endpoint_b:app --port 8001 --reload
```

## Flujo

1. Cliente envía archivos + metadata JSON a endpoint_a
2. endpoint_a reenvía a endpoint_b usando httpx con FormData
3. endpoint_b procesa y guarda los archivos en sus paths correspondientes