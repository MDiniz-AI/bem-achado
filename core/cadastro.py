
import sqlite3
import re
import unicodedata
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "bem_achado.db"


def normalizar_nome(nome):
    texto = unicodedata.normalize("NFKD", nome)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    texto = texto.lower()
    texto = re.sub(r"[^a-z0-9]+", " ", texto)
    return texto.strip()


def conectar():
    conexao = sqlite3.connect(DATABASE_PATH, timeout=5)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    conexao.execute("PRAGMA busy_timeout = 5000")
    return conexao


def cadastrar_produto(
    nome,
    categoria=None,
    descricao=None,
    problema_resolvido=None,
    potencial_visual=None
):
    if not nome or not nome.strip():
        raise ValueError("O nome do produto é obrigatório.")

    if potencial_visual is not None and not 1 <= potencial_visual <= 5:
        raise ValueError("O potencial visual deve estar entre 1 e 5.")

    normalizado = normalizar_nome(nome)

    conexao = conectar()

    try:
        existente = conexao.execute(
            """
            SELECT id, name
            FROM products
            WHERE normalized_name = ?
            LIMIT 1
            """,
            (normalizado,)
        ).fetchone()

        if existente:
            return {
                "id": existente["id"],
                "nome": existente["name"],
                "criado": False
            }

        cursor = conexao.execute(
            """
            INSERT INTO products (
                name,
                normalized_name,
                category,
                description,
                problem_solved,
                visual_score
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                nome.strip(),
                normalizado,
                categoria,
                descricao,
                problema_resolvido,
                potencial_visual
            )
        )

        conexao.commit()

        return {
            "id": cursor.lastrowid,
            "nome": nome.strip(),
            "criado": True
        }

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def cadastrar_oferta(
    produto_id,
    plataforma,
    external_id,
    product_url,
    affiliate_url=None,
    shop_id=None,
    shop_name=None,
    shop_type=None,
    image_url=None
):
    campos_obrigatorios = {
        "plataforma": plataforma,
        "external_id": external_id,
        "product_url": product_url
    }

    for campo, valor in campos_obrigatorios.items():
        if not valor or not str(valor).strip():
            raise ValueError(f"O campo {campo} é obrigatório.")

    conexao = conectar()

    try:
        cursor = conexao.execute(
            """
            INSERT INTO offers (
                product_id,
                platform,
                external_id,
                shop_id,
                shop_name,
                shop_type,
                product_url,
                affiliate_url,
                image_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(platform, external_id)
            DO UPDATE SET
                product_id = excluded.product_id,
                shop_id = excluded.shop_id,
                shop_name = excluded.shop_name,
                shop_type = excluded.shop_type,
                product_url = excluded.product_url,
                affiliate_url = excluded.affiliate_url,
                image_url = excluded.image_url,
                last_seen = CURRENT_TIMESTAMP,
                active = 1
            """,
            (
                produto_id,
                plataforma.strip().lower(),
                str(external_id).strip(),
                shop_id,
                shop_name,
                shop_type,
                product_url,
                affiliate_url,
                image_url
            )
        )

        conexao.commit()

        oferta = conexao.execute(
            """
            SELECT id
            FROM offers
            WHERE platform = ? AND external_id = ?
            """,
            (
                plataforma.strip().lower(),
                str(external_id).strip()
            )
        ).fetchone()

        return oferta["id"]

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def registrar_snapshot(
    oferta_id,
    preco_min=None,
    preco_max=None,
    comissao_taxa=None,
    comissao_valor=None,
    vendas=None,
    avaliacao=None,
    desconto=None,
    raw_json=None
):
    conexao = conectar()

    try:
        cursor = conexao.execute(
            """
            INSERT INTO offer_snapshots (
                offer_id,
                price_min,
                price_max,
                commission_rate,
                commission_amount,
                sales,
                rating,
                discount_rate,
                raw_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                oferta_id,
                preco_min,
                preco_max,
                comissao_taxa,
                comissao_valor,
                vendas,
                avaliacao,
                desconto,
                raw_json
            )
        )

        conexao.commit()
        return cursor.lastrowid

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    print("Módulo de cadastro Bem Achado carregado.")
    print("Funções disponíveis:")
    print("- cadastrar_produto()")
    print("- cadastrar_oferta()")
    print("- registrar_snapshot()")
