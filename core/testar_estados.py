
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

from core.database import DATABASE_PATH
from core.gerenciador_posts import (
    reservar_oferta,
    atualizar_post
)


def esperar_erro(descricao, funcao):

    try:
        funcao()

    except ValueError as erro:
        print(f"[OK] {descricao}: {erro}")

    else:
        raise AssertionError(
            f"Proteção falhou: {descricao}"
        )


def testar_estados():

    print("\n===== TESTE DE ESTADOS =====\n")

    with tempfile.TemporaryDirectory() as pasta:

        banco_teste = Path(pasta) / "teste.db"

        origem = sqlite3.connect(DATABASE_PATH)
        destino = sqlite3.connect(banco_teste)

        try:
            origem.backup(destino)

        finally:
            origem.close()
            destino.close()

        with patch(
            "core.database.DATABASE_PATH",
            banco_teste
        ):

            oferta = reservar_oferta(
                "instagram_teste_estados"
            )

            if oferta is None:
                raise RuntimeError(
                    "Nenhuma oferta disponível para teste."
                )

            post_id = oferta["post_id"]

            esperar_erro(
                "Salto de etapas bloqueado",
                lambda: atualizar_post(
                    post_id,
                    "pending",
                    status="published"
                )
            )

            esperar_erro(
                "Legenda obrigatória",
                lambda: atualizar_post(
                    post_id,
                    "pending",
                    status="generated"
                )
            )

            atualizar_post(
                post_id,
                "pending",
                status="generated",
                caption="Legenda de teste"
            )

            esperar_erro(
                "Status anterior incorreto",
                lambda: atualizar_post(
                    post_id,
                    "pending",
                    status="generated"
                )
            )

            atualizar_post(
                post_id,
                "generated",
                status="uploaded",
                image_url="https://example.com/teste.jpg"
            )

            atualizar_post(
                post_id,
                "uploaded",
                status="processing",
                container_id="container_teste"
            )

            atualizar_post(
                post_id,
                "processing",
                status="publishing"
            )

            esperar_erro(
                "Falha incerta protegida",
                lambda: atualizar_post(
                    post_id,
                    "publishing",
                    status="failed",
                    error_message="Timeout"
                )
            )

            atualizar_post(
                post_id,
                "publishing",
                status="published",
                external_post_id="publicacao_teste",
                published_at="2026-12-12 16:00:00"
            )

            esperar_erro(
                "Retrocesso bloqueado",
                lambda: atualizar_post(
                    post_id,
                    "published",
                    status="pending"
                )
            )

            print("\n[SUCESSO] Testes concluídos!")

    print("[OK] Banco temporário removido.")
    print("[OK] Banco original preservado.")


if __name__ == "__main__":
    testar_estados()
