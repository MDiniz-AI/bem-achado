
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



TRANSICOES_PERMITIDAS = {
    "pending": {"generated", "failed"},
    "generated": {"uploaded", "failed"},
    "uploaded": {"processing", "failed"},
    "processing": {"publishing", "failed"},
    "publishing": {"published"},
    "published": set(),
    "failed": set()
}


def atualizar_post(post_id, status_esperado, **campos):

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
        conexao.execute("BEGIN IMMEDIATE")

        post = conexao.execute("""
            SELECT *
            FROM posts
            WHERE id = ?
        """, (post_id,)).fetchone()

        if post is None:
            raise ValueError(
                f"Publicação {post_id} não encontrada."
            )

        status_atual = post["status"]

        if status_atual != status_esperado:
            raise ValueError(
                f"Status esperado: {status_esperado}. "
                f"Status atual: {status_atual}."
            )

        novo_status = campos.get("status", status_atual)

        if novo_status != status_atual:

            permitidas = TRANSICOES_PERMITIDAS.get(
                status_atual, set()
            )

            if novo_status not in permitidas:
                raise ValueError(
                    f"Transição inválida: "
                    f"{status_atual} -> {novo_status}"
                )

        dados = dict(post)
        dados.update(campos)

        obrigatorios = {
            "generated": ("caption",),
            "uploaded": ("image_url",),
            "processing": ("container_id",),
            "publishing": ("container_id",),
            "published": (
                "external_post_id",
                "published_at"
            ),
            "failed": ("error_message",)
        }

        for campo in obrigatorios.get(novo_status, ()):

            valor = dados.get(campo)

            if valor is None or not str(valor).strip():
                raise ValueError(
                    f"Campo obrigatório para "
                    f"{novo_status}: {campo}"
                )

        atribuicoes = ", ".join(
            f"{campo} = ?" for campo in campos
        )

        valores = list(campos.values())
        valores.extend([post_id, status_esperado])

        cursor = conexao.execute(
            f"""
            UPDATE posts
            SET {atribuicoes},
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
                AND status = ?
            """,
            valores
        )

        if cursor.rowcount != 1:
            raise RuntimeError(
                "Publicação alterada inesperadamente."
            )

        conexao.commit()

        print(
            f"[OK] Publicação {post_id}: "
            f"{status_atual} -> {novo_status}"
        )

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def listar_publicacoes_pendentes(plataforma="instagram"):

    conexao = conectar()

    try:
        registros = conexao.execute("""
            SELECT
                pub.*,
                p.name AS nome_produto

            FROM posts pub

            JOIN offers o
                ON o.id = pub.offer_id

            JOIN products p
                ON p.id = o.product_id

            WHERE pub.platform = ?
                AND pub.status != 'published'

            ORDER BY pub.created_at ASC, pub.id ASC

        """, (plataforma,)).fetchall()

        return [dict(registro) for registro in registros]

    finally:
        conexao.close()