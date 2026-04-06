# Streaming Real con request.stream()

## Cuándo usar este método

Cuando necesitas procesar los bytes **mientras llegan** del network, sin esperar a recibir todo el body.

## Ejemplo

```python
from fastapi import FastAPI, Request
from pathlib import Path

app = FastAPI()

UPLOAD_DIR = Path("data")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@app.post("/upload")
async def upload(request: Request):
    """
    Streaming real: procesa mientras llegan los bytes
    """
    target_path = UPLOAD_DIR / "uploaded_file.bin"
    
    with open(target_path, "wb") as f:
        async for chunk in request.stream():
            f.write(chunk)
    
    return {"status": "saved", "path": str(target_path)}
```

## Diferencias con UploadFile

| Aspecto | request.stream() | UploadFile |
|---------|------------------|------------|
| Timing | Mientras llegan | Después de recibir todo |
| Parsing | Manual | Automático |
| Multipart |自行解析 | FastAPI lo hace |
| Memoria | Bytes llegan uno a uno | Todo a SpooledTemporaryFile |

## Consideraciones

- No puedes usar `files: List[UploadFile]` - solo un streamgenérico
- Tienes que自行parsear el multipart si hay metadata
- Más complejo, pero真正的streaming

## Limitación importante

Con `request.stream()` recibes un stream de bytes crus, sin parsed fields:

```
Bytes crudos: [-----metadata-----][---file1---][---file2---]
                ↑ no sabes dónde empieza cada cosa
```

Necesitas **parsear el multipart manualmente** para:
1. Separar qué bytes son metadata y qué son archivos
2. Identificar cada file boundary
3. Extraer el filename de cada parte

## Soluciones posibles para asociar metadata

1. **Un request por archivo** - simple pero múltiples requests
2. **Enviar metadata en headers** - por cada archivo (poco común)
3. **Embeber file_id en el filename** - tu solución actual

## Conclusión

Para tu caso con `file_id` como filename, **no necesitas streaming real**. El método actual con `UploadFile` es suficiente y más simple.
