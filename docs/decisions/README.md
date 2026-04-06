# Decisions

## Plan Elegido: file_id como filename

### Opción evaluada

| Plan | Pros | Contras |
|------|------|---------|
| `request.stream()` | Streaming real | Complex parsing multipart, no es necesario |
| **file_id como filename** | Simple, robusto, no depende del orden | - |

### Por qué este plan

1. **No depende del orden** - metadata como dict + filename = file_id
2. **Simple** - código fácil de mantener
3. **Suficiente** - archivos pequeños, no necesitas streaming real
4. **Funciona** - ya está verificado en investigacion

### Resultado

```
data/documents/file1.pdf
data/images/file2.jpg
```

Simula S3: raíz `data/` + path del metadata.
