import uuid
import random
from pathlib import Path


def generate_metadata(files: list) -> dict:
    """
    Genera metadata dict {file_id: path} para cada archivo.

    - file_id = uuid + extension
    - path = {random_folders}/{file_id} (1-2 subfolders aleatorios)

    Returns:
        dict: {file_id: target_path}
    """
    metadata = {}
    for file in files:
        ext = Path(file.filename).suffix
        file_id = str(uuid.uuid4()) + ext

        # Generar 1-2 subfolders aleatorios
        num_folders = random.randint(1, 2)
        folders = [str(uuid.uuid4())[:8] for _ in range(num_folders)]
        target_path = f"{'/'.join(folders)}/{file_id}"

        metadata[file_id] = target_path
    return metadata
