import json
from pathlib import Path

from core.catalogo import listar_ofertas_publicas


BASE_DIR = Path(__file__).resolve().parent.parent
CATALOGO_PATH = BASE_DIR / "catalogo_publico.json"

CAMPOS_PUBLICOS = (
    "nome",
    "categoria",
    "descricao",
    "problema_resolvido",
    "plataforma",
    "image_url",
    "affiliate_url",
)


def exportar_catalogo():
    ofertas = listar_ofertas_publicas()

    catalogo = [
        {
            campo: oferta.get(campo)
            for campo in CAMPOS_PUBLICOS
        }
        for oferta in ofertas
    ]

    temporario = CATALOGO_PATH.with_suffix(".tmp")

    temporario.write_text(
        json.dumps(
            catalogo,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    temporario.replace(CATALOGO_PATH)

    print("\n===== CATÁLOGO BEM ACHADO =====")
    print(f"Ofertas exportadas: {len(catalogo)}")
    print(f"Arquivo: {CATALOGO_PATH}")
    print("Catálogo exportado com sucesso!")


if __name__ == "__main__":
    exportar_catalogo()