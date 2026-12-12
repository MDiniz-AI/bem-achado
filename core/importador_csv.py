
import csv
from pathlib import Path

from cadastro import (
    cadastrar_produto,
    cadastrar_oferta,
    registrar_snapshot
)


CAMPOS_OBRIGATORIOS = {
    "nome",
    "plataforma",
    "external_id",
    "product_url"
}


def converter_numero(valor, campo):
    if valor is None or valor.strip() == "":
        return None

    try:
        return float(valor.replace(",", "."))
    except ValueError:
        raise ValueError(
            f"Valor inválido no campo '{campo}': {valor}"
        )


def importar_csv(caminho):
    arquivo = Path(caminho)

    if not arquivo.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {arquivo}"
        )

    importados = 0
    ignorados = 0
    erros = []

    with arquivo.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as f:

        leitor = csv.DictReader(f)

        if not leitor.fieldnames:
            raise ValueError("CSV sem cabeçalho.")

        campos = set(leitor.fieldnames)
        faltantes = CAMPOS_OBRIGATORIOS - campos

        if faltantes:
            raise ValueError(
                "Colunas obrigatórias ausentes: "
                + ", ".join(sorted(faltantes))
            )

        for numero_linha, linha in enumerate(leitor, start=2):
            try:
                nome = linha["nome"].strip()

                if not nome:
                    raise ValueError("Nome do produto vazio.")

                produto = cadastrar_produto(
                    nome=nome,
                    categoria=linha.get("categoria"),
                    descricao=linha.get("descricao"),
                    problema_resolvido=linha.get(
                        "problema_resolvido"
                    ),
                    potencial_visual=converter_numero(
                        linha.get("visual_score"),
                        "visual_score"
                    )
                )

                oferta_id = cadastrar_oferta(
                    produto_id=produto["id"],
                    plataforma=linha["plataforma"],
                    external_id=linha["external_id"],
                    product_url=linha["product_url"],
                    affiliate_url=linha.get("affiliate_url"),
                    shop_id=linha.get("shop_id"),
                    shop_name=linha.get("shop_name"),
                    shop_type=linha.get("shop_type"),
                    image_url=linha.get("image_url")
                )

                tem_snapshot = any(
                    (linha.get(campo) or "").strip()
                    for campo in (
                        "preco_min",
                        "preco_max",
                        "comissao_taxa",
                        "comissao_valor",
                        "vendas",
                        "avaliacao",
                        "desconto"
                    )
                )

                if tem_snapshot:
                    registrar_snapshot(
                        oferta_id=oferta_id,
                        preco_min=converter_numero(
                            linha.get("preco_min"), "preco_min"
                        ),
                        preco_max=converter_numero(
                            linha.get("preco_max"), "preco_max"
                        ),
                        comissao_taxa=converter_numero(
                            linha.get("comissao_taxa"),
                            "comissao_taxa"
                        ),
                        comissao_valor=converter_numero(
                            linha.get("comissao_valor"),
                            "comissao_valor"
                        ),
                        vendas=converter_numero(
                            linha.get("vendas"), "vendas"
                        ),
                        avaliacao=converter_numero(
                            linha.get("avaliacao"), "avaliacao"
                        ),
                        desconto=converter_numero(
                            linha.get("desconto"), "desconto"
                        )
                    )

                importados += 1

            except Exception as erro:
                ignorados += 1
                erros.append(
                    f"Linha {numero_linha}: {erro}"
                )

    return {
        "importados": importados,
        "ignorados": ignorados,
        "erros": erros
    }


if __name__ == "__main__":
    caminho = input("Caminho do arquivo CSV: ").strip().strip('"')

    try:
        resultado = importar_csv(caminho)

        print("\n===== RESULTADO DA IMPORTAÇÃO =====")
        print("Importados:", resultado["importados"])
        print("Ignorados:", resultado["ignorados"])

        for erro in resultado["erros"]:
            print("[ERRO]", erro)

    except Exception as erro:
        print("\nFalha na importação:", erro)
