
from core.database import conectar


def reservar_oferta(plataforma="instagram"):
    """
    Seleciona uma oferta elegível e reserva
    sua publicação de forma atômica.
    """

    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        oferta = conexao.execute("""
            SELECT
                p.id AS product_id,
                p.name AS nome,
                p.category AS categoria,
                p.description AS descricao,
                p.problem_solved AS problema_resolvido,
                o.id AS offer_id,
                o.platform AS plataforma,
                o.image_url,
                o.affiliate_url

            FROM products p

            JOIN offers o
                ON o.product_id = p.id

            WHERE p.status IN ('approved', 'produced')
                AND o.active = 1
                AND o.platform IN (
                    'mercado_livre', 'shopee'
                )
                AND o.affiliate_url IS NOT NULL
                AND TRIM(o.affiliate_url) != ''
                AND o.image_url IS NOT NULL
                AND TRIM(o.image_url) != ''

                AND NOT EXISTS (
                    SELECT 1
                    FROM posts pub
                    WHERE pub.offer_id = o.id
                        AND pub.platform = ?
                )

            ORDER BY o.first_seen DESC, o.id DESC

            LIMIT 1
        """, (plataforma,)).fetchone()

        if oferta is None:
            conexao.rollback()
            print("[INFO] Nenhuma oferta disponível.")
            return None

        cursor = conexao.execute("""
            INSERT INTO posts (
                offer_id,
                platform,
                status
            )
            VALUES (?, ?, 'pending')
        """, (
            oferta["offer_id"],
            plataforma
        ))

        post_id = cursor.lastrowid

        conexao.commit()

        resultado = dict(oferta)
        resultado["post_id"] = post_id

        print(f"[OK] Publicação reservada: {post_id}")

        return resultado

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def atualizar_post(post_id, **campos):

    permitidos = {
        "status",
        "external_post_id",
        "container_id",
        "image_url",
        "caption",
        "error_message",
        "post_url",
        "published_at"
    }

    if not campos:
        return

    invalidos = set(campos) - permitidos

    if invalidos:
        raise ValueError(f"Campos inválidos: {invalidos}")

    conexao = conectar()

    try:
        atribuicoes = ", ".join(
            f"{campo} = ?" for campo in campos
        )

        valores = list(campos.values())
        valores.append(post_id)

        cursor = conexao.execute(
            f"""
            UPDATE posts
            SET {atribuicoes},
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            valores
        )

        if cursor.rowcount != 1:
            raise ValueError(
                f"Publicação {post_id} não encontrada."
            )

        conexao.commit()

        print(f"[OK] Publicação {post_id} atualizada.")

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()
