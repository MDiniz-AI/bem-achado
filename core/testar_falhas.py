
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

from core.database import DATABASE_PATH, conectar
from core.orquestrador import executar_publicacao


def testar_falha(etapa, status_esperado):

    print(f"\n===== TESTANDO FALHA: {etapa} =====")

    with tempfile.TemporaryDirectory() as pasta:

        banco_teste = Path(pasta) / "teste.db"

        origem = sqlite3.connect(DATABASE_PATH)
        destino = sqlite3.connect(banco_teste)

        try:
            origem.backup(destino)

        finally:
            origem.close()
            destino.close()

        with (
            patch(
                "core.database.DATABASE_PATH",
                banco_teste
            ),
            patch(
                "core.orquestrador.gerar_post",
                return_value={
                    "foto_disponivel": True,
                    "arquivo_imagem": Path("teste.jpg"),
                    "legenda": "Legenda simulada."
                }
            ),
            patch(
                "core.orquestrador.hospedar_imagem",
                return_value="https://example.com/teste.jpg"
            ),
            patch(
                "core.orquestrador.criar_midia",
                return_value="container_teste"
            ),
            patch(
                "core.orquestrador.aguardar_processamento",
                return_value=True
            ),
            patch(
                "core.orquestrador.publicar_midia",
                return_value="media_teste"
            ) as publicar_mock
        ):

            with patch(
                f"core.orquestrador.{etapa}",
                side_effect=TimeoutError(
                    f"Falha simulada em {etapa}"
                )
            ) as falha_mock:

                try:
                    executar_publicacao(autorizar=True)

                except TimeoutError as erro:
                    print(f"[OK] Falha capturada: {erro}")

                else:
                    raise AssertionError(
                        "A falha deveria ter sido propagada."
                    )

                falha_mock.assert_called_once()

            conexao = conectar()

            try:
                post = conexao.execute("""
                    SELECT *
                    FROM posts
                    WHERE platform = 'instagram'
                    ORDER BY id DESC
                    LIMIT 1
                """).fetchone()

                assert post is not None

                assert post["status"] == status_esperado, (
                    f"Esperado: {status_esperado}. "
                    f"Encontrado: {post['status']}"
                )

                assert post["error_message"]
                assert post["external_post_id"] is None
                assert post["published_at"] is None

                publicar_mock.assert_not_called()

                if status_esperado == "publishing":
                    assert post["container_id"] == "container_teste"

                print(f"[OK] Status preservado: {post['status']}")
                print("[OK] Erro registrado no banco.")
                print("[OK] Nenhum sucesso falso registrado.")
                print("[OK] Nenhuma repetição automática.")

            finally:
                conexao.close()


def testar_falhas():

    testar_falha(
        "hospedar_imagem",
        "failed"
    )

    testar_falha(
        "aguardar_processamento",
        "failed"
    )

    testar_falha(
        "publicar_midia",
        "publishing"
    )

    print("\n[SUCESSO] Todos os testes de falha passaram!")
    print("[OK] Banco original preservado.")
    print("[OK] Nenhuma publicação real realizada.")


if __name__ == "__main__":
    testar_falhas()
