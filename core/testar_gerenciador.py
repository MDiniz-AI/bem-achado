
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

from core.database import conectar
from core.gerenciador_posts import reservar_oferta


def testar():

    with tempfile.TemporaryDirectory() as pasta:

        banco_teste = Path(pasta) / "teste.db"

        origem = conectar()
        destino = sqlite3.connect(banco_teste)

        try:
            origem.backup(destino)
        finally:
            destino.close()
            origem.close()

        print("[OK] Banco temporário criado.")

        with patch(
            "core.database.DATABASE_PATH",
            banco_teste
        ):

            primeira = reservar_oferta(
                "instagram_teste"
            )

            segunda = reservar_oferta(
                "instagram_teste"
            )

            if primeira is None:
                raise RuntimeError(
                    "Nenhuma oferta disponível para teste."
                )

            print(
                "[OK] Primeira oferta:",
                primeira["nome"]
            )

            if segunda is not None:

                assert (
                    primeira["offer_id"]
                    != segunda["offer_id"]
                ), "Oferta duplicada!"

                print("[OK] Outra oferta selecionada.")

            else:
                print("[OK] Reserva duplicada impedida.")

            print("\n[SUCESSO] Gerenciador aprovado!")

    print("[OK] Banco temporário removido.")
    


if __name__ == "__main__":
    testar()
