
import sqlite3

from pathlib import Path
from tempfile import TemporaryDirectory

from core.database import conectar
from core.cadastro import (
    cadastrar_produto,
    cadastrar_oferta,
    registrar_snapshot
)


def contar_registros(conexao):
    tabelas = (
        "products",
        "offers",
        "offer_snapshots"
    )

    return {
        tabela: conexao.execute(
            f"SELECT COUNT(*) FROM {tabela}"
        ).fetchone()[0]
        for tabela in tabelas
    }


def testar_commit(conexao):
    antes = contar_registros(conexao)

    conexao.execute("BEGIN IMMEDIATE")

    try:
        produto = cadastrar_produto(
            nome="Organizador Teste Transacao",
            categoria="Organização",
            potencial_visual=5,
            conexao=conexao
        )

        oferta_id = cadastrar_oferta(
            produto_id=produto["id"],
            plataforma="mercado_livre",
            external_id="TESTE_TRANSACAO_001",
            product_url="https://example.com/produto",
            conexao=conexao
        )

        registrar_snapshot(
            oferta_id=oferta_id,
            preco_min=27.90,
            preco_max=27.90,
            comissao_taxa=17,
            comissao_valor=4.74,
            vendas=1000,
            avaliacao=4.8,
            desconto=60,
            conexao=conexao
        )

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    depois = contar_registros(conexao)

    for tabela in antes:
        assert depois[tabela] == antes[tabela] + 1, (
            f"Falha no commit: {tabela}"
        )

    print("[OK] Commit: três registros salvos.")


def testar_rollback(conexao):
    antes = contar_registros(conexao)

    conexao.execute("BEGIN IMMEDIATE")

    try:
        produto = cadastrar_produto(
            nome="Produto Teste Rollback",
            categoria="Teste",
            conexao=conexao
        )

        oferta_id = cadastrar_oferta(
            produto_id=produto["id"],
            plataforma="mercado_livre",
            external_id="TESTE_ROLLBACK_001",
            product_url="https://example.com/rollback",
            conexao=conexao
        )

        registrar_snapshot(
            oferta_id=oferta_id,
            preco_min=10,
            conexao=conexao
        )

        # Simula uma falha antes do commit.
        raise RuntimeError("Falha simulada.")

    except RuntimeError as erro:
        conexao.rollback()

        if str(erro) != "Falha simulada.":
            raise

        print("[OK] Falha simulada detectada.")

    except Exception:
        conexao.rollback()
        raise

    depois = contar_registros(conexao)

    assert antes == depois, (
        "Rollback falhou: registros permaneceram no banco."
    )

    print("[OK] Rollback: nenhum registro parcial.")


def main():
    print("\n===== TESTE DE CADASTRO BEM ACHADO =====\n")

    with TemporaryDirectory() as pasta:
        caminho = Path(pasta) / "teste.db"

        origem = conectar()
        destino = sqlite3.connect(caminho)

        try:
            origem.backup(destino)
        finally:
            origem.close()
            destino.close()

        conexao = sqlite3.connect(caminho)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")

        try:
            print("[OK] Banco temporário criado.")

            testar_commit(conexao)
            testar_rollback(conexao)

            integridade = conexao.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            assert integridade == "ok"

            print("[OK] Integridade confirmada.")

        finally:
            conexao.close()

    print("[OK] Banco temporário removido.")
    print("\n[SUCESSO] Cadastro atômico aprovado!")


if __name__ == "__main__":
    main()
