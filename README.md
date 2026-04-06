objetivo 

crear dos endpoit

el primero que reciba un array de files y un array de json con la siguiente estructura
el name de la imagen es unico, 
lo que se requiere es que cada archivo tenga su propio path pero se subiran multiples archivos asi que mejor se usaran un solo endpoint para subir multiples archivos

desde el servicio a , y el servicio b los recibira de igual forma con arrays y json con los path correspondientes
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


uv run uvicorn endpoint_a:app --reload
uv run uvicorn endpoint_b:app --reload

uv run uvicorn endpoint_b:app --port 8081 --reload