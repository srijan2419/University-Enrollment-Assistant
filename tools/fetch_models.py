"""Fetch immutable, hash-checked public model assets once during image build."""
import hashlib
import os
from pathlib import Path
import shutil
import urllib.request

REV = "311454e83bc784267fd7eef5940ee854144abbec"
WEIGHTS = Path(os.environ.get("MODEL_DIR", "weights"))
ASSETS = {
    "tokenizer.json": "d7af4599a1914d04aaf44839418757f40ccca4c78033edeba369484978378335",
    "onnx/encoder_model_quantized.onnx": "968ce399b8dcdfd4c36833db51e9f78f327f7272ee9e2777fc2b3c8693208e90",
    "onnx/decoder_model_quantized.onnx": "7f090cbd1281a9c896a070b424ceb18df45da6e78d16895a14c72387708db216",
}

def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

def fetch():
    WEIGHTS.mkdir(exist_ok=True, parents=True)
    for remote, wanted in ASSETS.items():
        path = WEIGHTS / Path(remote).name
        cache_dir = os.environ.get("MODEL_CACHE")
        cached = Path(cache_dir) / path.name if cache_dir else None
        if cached and cached.is_file() and digest(cached) == wanted:
            shutil.copyfile(cached, path)
        if path.is_file() and digest(path) == wanted:
            continue
        part = path.with_suffix(".part")
        try:
            url = f"https://huggingface.co/Xenova/flan-t5-small/resolve/{REV}/{remote}"
            with urllib.request.urlopen(url, timeout=150) as response, part.open("wb") as file:
                shutil.copyfileobj(response, file)
            if digest(part) != wanted:
                raise ValueError(f"Checksum mismatch: {path.name}")
            part.replace(path)
        finally:
            part.unlink(missing_ok=True)

if __name__ == "__main__":
    fetch()
