# Investigación: ¿El orden en FormData afecta el stream?

## Hallazgo principal

**httpx NO garantiza el orden de los campos en multipart/form-data.**

Según la discusión en [httpx#2655](https://github.com/encode/httpx/discussions/2655):

> "When sending a multipart file upload, it looks like httpx sends all the data fields before sending the files."

El código de httpx (`_multipart.py`) procesa primero `data.items()` y luego `files.items()`, lo que significa que **siempre envía los campos de datos primero, luego los archivos**.

```python
# httpx/_multipart.py líneas 244-256
def _iter_fields(self, data: RequestData, files: RequestFiles):
    # primero TODOS los data fields (líneas 247-252)
    for name, value in data.items():
        if isinstance(value, (tuple, list)):
            for item in value:
                yield DataField(name=name, value=item)
        else:
            yield DataField(name=name, value=value)
    
    # luego TODOS los files (líneas 254-256)
    file_items = files.items() if isinstance(files, typing.Mapping) else files
    for name, value in file_items:
        yield FileField(name=name, value=value)
```

## Implicación para streaming

**No se puede depender del orden** para saber qué metadata pertenece a qué archivo en un flujo streaming.

### Soluciones alternativas:

1. **Embeber metadata en el filename** (ej: `file1.pdf|name=file1.pdf|path=docs/file1.pdf`)

2. **Usar un JSON único al final** - el cliente envía metadata al final, y endpoint_b lo procesa al recibir todo el body

3. **Usar headers** (menos común en multipart)

4. **No hacer streaming real** - cargar todo en memoria y procesar después (más simple)

## Conclusión

El orden en FormData **no es confiable** para streaming. La opción más práctica es:

- **NO hacer streaming puro** - simplemente pasar metadata como campo regular y procesarlo después de recibir todos los archivos
- O usar una nomenclatura especial en los filenames para incluir la metadata

### ¿Por qué no hay streaming a nivel de request?

**FastAPI/Uvicorn recibe el body completo primero**, luego lo parsea y pasa los UploadFile al handler:

```
Cliente → [HTTP body completo] → Uvicorn parsea multipart → FastAPI endpoint
                                                              ↓
                                                    UploadFile (spooled to disk)
```

No puedes procesar mientras llegan los bytes del network. Pero **sí puedes hacer streaming dentro del handler**:

```python
# Streaming DENTRO del handler (después de recibir todo el body)
CHUNK_SIZE = 1024 * 1024  # 1MB
async with aiofiles.open(path, "wb") as f:
    while chunk := await file.read(CHUNK_SIZE):
        await f.write(chunk)  # escribe mientras lee (no mientras llegan del network)
```

### Solución aplicada: file_id como filename

En lugar de depender del orden, el metadata se pasa como dict donde la key es el `file_id` y el filename del archivo es ese mismo `file_id`:

```python
# metadata: {"file_123": "docs/contract.pdf", "file_456": "images/photo.jpg"}
# files: UploadFile(filename="file_123"), UploadFile(filename="file_456")

for file in files:
    file_id = file.filename  # "file_123"
    target_path = metadata_dict[file_id]  # "docs/contract.pdf"
```

**Ventajas:**
- No depende del orden de llegada
- Mapeo directo por filename = file_id
- Simple y robusto

---

**Fuentes:**
- [httpx Discussion #2655: Cannot control field order](https://github.com/encode/httpx/discussions/2655)
- [FastAPI Issue #4384: File parameter must be listed first](https://github.com/tiangolo/fastapi/issues/4384)
