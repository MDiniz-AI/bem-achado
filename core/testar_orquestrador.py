
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

from core.database import DATABASE_PATH, conectar
from core.orquestrador import executar_publicacao


def testar_orquestrador():

    print("\n===== TESTE DO ORQUESTRADOR =====\n")

    with tempfile.TemporaryDirectory() as pasta:

        banco_teste = Path(pasta) / "teste.db"

        origem = sqlite3.connect(DATABASE_PATH)
        destino = sqlite3.connect(banco_teste)

        try:
            origem.backup(destino)

        finally:
            origem.close()
            destino.close()

        resultado_simulado = {
            "foto_disponivel": True,
            "arquivo_imagem": Path("teste.jpg"),
            "legenda": "Publicação simulada Bem Achado."
        }

        with (
            patch(
                "core.database.DATABASE_PATH",
                banco_teste
            ),
            patch(
                "core.orquestrador.gerar_post",
                return_value=resultado_simulado
            ),
            patch(
                "core.orquestrador.hospedar_imagem",
                return_value="https://example.com/teste.jpg"
            ),
            patch(
                "core.orquestrador.criar_midia",
                return_value="container_simulado"
            ),
            patch(
                "core.orquestrador.aguardar_processamento",
                return_value=True
            ),
            patch(
                "core.orquestrador.publicar_midia",
                return_value="media_simulada"
            ) as publicar_mock
        ):

            media_id = executar_publicacao(autorizar=True)
            
            assert media_id == "media_simulada"

            publicar_mock.assert_called_once_with(
                "container_simulado"
            )

            conexao = conectar()

            try:
                post = conexao.execute("""
                    SELECT *
                    FROM posts
                    WHERE external_post_id = ?
                        AND platform = 'instagram'
                """, (media_id,)).fetchone()

                assert post is not None
                assert post["status"] == "published"
                assert post["published_at"] is not None
                assert post["container_id"] == "container_simulado"
                assert post["image_url"] == "https://example.com/teste.jpg"
                assert post["caption"] == resultado_simulado["legenda"]

                print("[OK] Publicação registrada corretamente.")
                print("[OK] Identificadores preservados.")
                print("[OK] Status final confirmado.")
                print("[OK] Data de publicação registrada.")
                print("[OK] Publicador chamado apenas uma vez.")

            finally:
                conexao.close()

        print("\n[SUCESSO] Orquestrador aprovado!")

    print("[OK] Banco temporário removido.")
    print("[OK] Nenhuma publicação real realizada.")


if __name__ == "__main__":
    testar_orquestrador()
