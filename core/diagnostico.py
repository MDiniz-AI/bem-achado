
from core.database import conectar


def verificar_tabelas(conexao):
    """Verifica se as tabelas esperadas existem."""

    esperadas = {
        "products",
        "offers",
        "offer_snapshots",
        "posts"
    }

    resultado = conexao.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    encontradas = {
        linha["name"] for linha in resultado.fetchall()
    }

    faltantes = esperadas - encontradas

    if faltantes:
        print(f"[ERRO] Tabelas ausentes: {faltantes}")
        return False

    print("[OK] Todas as tabelas foram encontradas.")
    return True


def verificar_indices(conexao):
    """Verifica os índices criados."""

    esperados = {
        "idx_offers_platform",
        "idx_offers_product",
        "idx_snapshots_offer_date",
        "idx_posts_offer",
        "idx_products_status",
        "idx_products_normalized_name"
    }

    resultado = conexao.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'index'
    """)

    encontrados = {
        linha["name"] for linha in resultado.fetchall()
    }

    faltantes = esperados - encontrados

    if faltantes:
        print(f"[ERRO] Índices ausentes: {faltantes}")
        return False

    print("[OK] Todos os índices foram encontrados.")
    return True


def verificar_triggers(conexao):
    """Verifica os triggers de atualização."""

    esperados = {
        "trg_products_updated_at",
        "trg_posts_updated_at"
    }

    resultado = conexao.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'trigger'
    """)

    encontrados = {
        linha["name"] for linha in resultado.fetchall()
    }

    faltantes = esperados - encontrados

    if faltantes:
        print(f"[ERRO] Triggers ausentes: {faltantes}")
        return False

    print("[OK] Todos os triggers foram encontrados.")
    return True


def verificar_views(conexao):
    """Verifica as views analíticas."""

    esperadas = {
        "v_top_opportunities"
    }

    resultado = conexao.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'view'
    """)

    encontradas = {
        linha["name"] for linha in resultado.fetchall()
    }

    faltantes = esperadas - encontradas

    if faltantes:
        print(f"[ERRO] Views ausentes: {faltantes}")
        return False

    print("[OK] Todas as views foram encontradas.")
    return True


def verificar_integridade(conexao):
    """Verifica a integridade do banco."""

    resultado = conexao.execute(
        "PRAGMA integrity_check;"
    ).fetchone()

    if resultado[0] == "ok":
        print("[OK] Integridade do banco confirmada.")
        return True

    print(f"[ERRO] Problema de integridade: {resultado[0]}")
    return False


def executar_diagnostico():
    """Executa todas as verificações."""

    conexao = conectar()

    try:
        print("\n===== DIAGNÓSTICO BEM ACHADO =====\n")

        verificacoes = [
            verificar_tabelas,
            verificar_indices,
            verificar_triggers,
            verificar_views,
            verificar_integridade
        ]

        resultados = [
            verificacao(conexao)
            for verificacao in verificacoes
        ]

        if all(resultados):
            print("\n[SUCESSO] Banco de dados aprovado!")
        else:
            print("\n[FALHA] Existem problemas para corrigir.")

    finally:
        conexao.close()


if __name__ == "__main__":
    executar_diagnostico()
