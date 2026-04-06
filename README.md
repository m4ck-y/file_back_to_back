# Objetivo

Subir múltiples archivos a través de dos endpoints: el primero recibe archivos + metadata y los reenvía al segundo, que los guarda.

## API

**Endpoint:** `POST /endpoint_a`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `files` | multipart | Archivos a subir |
| `metadata` | string (JSON) | `[{"name": "file.pdf", "path": "ruta/file.pdf"}]` |

## Comandos

```bash
uv run uvicorn endpoint_a:app --reload      # Puerto 8000
uv run uvicorn endpoint_b:app --port 8001   # Puerto 8001
```