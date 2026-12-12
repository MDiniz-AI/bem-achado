
import json

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from core.database import conectar
from core.cadastro import (
    cadastrar_produto,
    cadastrar_oferta,
    registrar_snapshot
)


def ler_texto(mensagem, obrigatorio=False):
    while True:
        valor = input(mensagem).strip()

        if valor:
            return valor

        if not obrigatorio:
            return None

        print("[AVISO] Campo obrigatório.")


def ler_numero(
    mensagem,
    minimo=0,
    maximo=None,
    inteiro=False
):
    while True:
        entrada = input(mensagem).strip()

        if not entrada:
            return None

        try:
            valor = Decimal(entrada.replace(",", "."))

            if not valor.is_finite():
                raise ValueError()

            if valor < minimo:
                raise ValueError()

            if maximo is not None and valor > maximo:
                raise ValueError()

            if inteiro:
                if valor != valor.to_integral_value():
                    raise ValueError()

                return int(valor)

            return float(valor)

        except (InvalidOperation, ValueError):
            print("[AVISO] Informe um número válido.")


def ler_url(mensagem, obrigatorio=False):
    while True:
        valor = ler_texto(mensagem, obrigatorio)

        if valor is None:
            return None

        if valor.startswith(("https://", "http://")):
            return valor

        print("[AVISO] Informe uma URL válida.")


def ler_plataforma():
    while True:
        print("\n1 - Mercado Livre")
        print("2 - Shopee")

        opcao = input("Plataforma: ").strip()

        if opcao == "1":
            return "mercado_livre"

        if opcao == "2":
            return "shopee"

        print("[AVISO] Plataforma inválida.")


def calcular_comissao(preco, taxa):
    if preco is None or taxa is None:
        return None

    valor = (
        Decimal(str(preco))
        * Decimal(str(taxa))
        / Decimal("100")
    )

    return float(
        valor.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    )


def main():
    print("\n===== CADASTRO BEM ACHADO =====\n")
    print("Campos opcionais podem ficar vazios.\n")

    nome = ler_texto("Nome: ", True)
    categoria = ler_texto("Categoria: ")
    descricao = ler_texto("Descrição: ")
    problema = ler_texto("Problema resolvido: ")

    visual = ler_numero(
        "Potencial visual (1 a 5): ",
        minimo=1,
        maximo=5,
        inteiro=True
    )

    plataforma = ler_plataforma()

    external_id = ler_texto(
        "ID original do anúncio: ",
        True
    )

    product_url = ler_url(
        "URL original do produto: ",
        True
    )

    affiliate_url = ler_url(
        "Link de afiliado: ",
        True
    )

    image_url = ler_url("URL da imagem: ")

    preco = ler_numero("Preço (R$): ")

    taxa = ler_numero(
        "Comissão (%): ",
        maximo=100
    )

    vendas = ler_numero(
        "Quantidade mínima vendida: ",
        inteiro=True
    )

    avaliacao = ler_numero(
        "Avaliação (0 a 5): ",
        maximo=5
    )

    desconto = ler_numero(
        "Desconto (%): ",
        maximo=100
    )

    comissao = calcular_comissao(preco, taxa)

    print("\n===== CONFIRMAÇÃO =====\n")
    print(f"Produto: {nome}")
    print(f"Categoria: {categoria}")
    print(f"Descrição: {descricao}")
    print(f"Problema resolvido: {problema}")
    print(f"Potencial visual: {visual}")
    print(f"Plataforma: {plataforma}")
    print(f"ID externo: {external_id}")
    print(f"URL original: {product_url}")
    print(f"Link de afiliado: {affiliate_url}")
    print(f"Imagem: {image_url}")
    print(f"Preço: {preco}")
    print(f"Taxa de comissão: {taxa}%")
    print(f"Comissão estimada: {comissao}")
    print(f"Vendas: {vendas}")
    print(f"Avaliação: {avaliacao}")
    print(f"Desconto: {desconto}%")

    confirmar = input(
        "\nConfirmar cadastro? (s/n): "
    ).strip().lower()

    if confirmar != "s":
        print("[INFO] Cadastro cancelado.")
        return

    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        produto = cadastrar_produto(
            nome=nome,
            categoria=categoria,
            descricao=descricao,
            problema_resolvido=problema,
            potencial_visual=visual,
            conexao=conexao
        )

        existente = conexao.execute(
            """
            SELECT product_id
            FROM offers
            WHERE platform = ?
              AND external_id = ?
            """,
            (plataforma, external_id)
        ).fetchone()

        if (
            existente
            and existente["product_id"] != produto["id"]
        ):
            raise ValueError(
                "Esta oferta já pertence a outro produto."
            )

        oferta_id = cadastrar_oferta(
            produto_id=produto["id"],
            plataforma=plataforma,
            external_id=external_id,
            product_url=product_url,
            affiliate_url=affiliate_url,
            image_url=image_url,
            conexao=conexao
        )

        snapshot_id = registrar_snapshot(
            oferta_id=oferta_id,
            preco_min=preco,
            preco_max=preco,
            comissao_taxa=taxa,
            comissao_valor=comissao,
            vendas=vendas,
            avaliacao=avaliacao,
            desconto=desconto,
            raw_json=json.dumps(
                {
                    "source": "manual",
                    "sales_is_lower_bound": (
                        vendas is not None
                    ),
                    "commission_is_estimated": True
                },
                ensure_ascii=False
            ),
            conexao=conexao
        )

        conexao.commit()

        print("\n[OK] Produto registrado.")
        print("[OK] Oferta vinculada.")
        print("[OK] Snapshot registrado.")

        print(f"\nProduto ID: {produto['id']}")
        print(f"Oferta ID: {oferta_id}")
        print(f"Snapshot ID: {snapshot_id}")

        print("\n[SUCESSO] Cadastro concluído!")

    except Exception as erro:
        conexao.rollback()

        print(f"\n[ERRO] {erro}")
        print("[INFO] Transação revertida.")
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    main()
