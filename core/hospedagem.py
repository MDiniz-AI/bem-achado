
import os
from pathlib import Path
from dotenv import load_dotenv

import cloudinary
import cloudinary.uploader

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)


def hospedar_imagem(arquivo):

    arquivo = Path(arquivo)

    if not arquivo.is_file():
        raise FileNotFoundError(arquivo)

    resultado = cloudinary.uploader.upload(
        str(arquivo),
        folder="bem_achado/posts",
        resource_type="image",
        unique_filename=True,
        overwrite=False
    )

    url = resultado["secure_url"]

    print("[OK] Imagem hospedada.")
    print("URL:", url)

    return url


if __name__ == "__main__":

    arquivo = BASE_DIR / "static" / "teste_instagram.jpg"

    hospedar_imagem(arquivo)
