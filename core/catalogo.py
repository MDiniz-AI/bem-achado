from core.database import conectar


def listar_ofertas_publicas():
    """
    Retorna as ofertas disponíveis
    para o catálogo público do Bem Achado.
    """

    conexao = conectar()

    try:
        ofertas = conexao.execute("""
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
                AND o.platform IN ('mercado_livre', 'shopee')
                AND o.affiliate_url IS NOT NULL
                AND TRIM(o.affiliate_url) != ''

            ORDER BY o.first_seen DESC, o.id DESC
        """).fetchall()

        return [dict(oferta) for oferta in ofertas]

    finally:
        conexao.close()