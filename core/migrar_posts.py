
import sqlite3
from datetime import datetime
from core.database import conectar, DATABASE_DIR


NOVAS_COLUNAS = {
    "status": """
        TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'generated',
                'uploaded',
                'processing',
                'publishing',
                'published',
                'failed'
            )
        )
    """,
    "external_post_id": "TEXT",
    "container_id": "TEXT",
    "image_url": "TEXT",
    "caption": "TEXT",
    "error_message": "TEXT"
}


def migrar():

    conexao = conectar()

    try:
        # BACKUP ANTES DA MIGRAÇÃO
        data = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        backup_path = (
            DATABASE_DIR / f"backup_{data}.db"
        )

        backup = sqlite3.connect(backup_path)

        try:
            conexao.backup(backup)
        finally:
            backup.close()

        print(f"[OK] Backup criado: {backup_path.name}")

        # INICIAR TRANSAÇÃO
        conexao.execute("BEGIN IMMEDIATE")

        colunas = {
            linha["name"]
            for linha in conexao.execute(
                "PRAGMA table_info(posts)"
            )
        }

        # ADICIONAR COLUNAS AUSENTES
        for nome, definicao in NOVAS_COLUNAS.items():

            if nome not in colunas:

                conexao.execute(
                    f"ALTER TABLE posts "
                    f"ADD COLUMN {nome} {definicao}"
                )

                print(f"[OK] Coluna criada: {nome}")

            else:
                print(f"[OK] Coluna existente: {nome}")

        # PRESERVAR PUBLICAÇÕES ANTERIORES
        conexao.execute("""
            UPDATE posts
            SET status = 'published'
            WHERE published_at IS NOT NULL
              AND status = 'pending'
        """)

        # ÍNDICE PARA CONSULTA DE PUBLICAÇÕES
        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
                idx_posts_offer_platform_status
            ON posts (
                offer_id,
                platform,
                status
            )
        """)

        # IMPEDIR IDs EXTERNOS DUPLICADOS
        conexao.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_posts_external_id
            ON posts (
                platform,
                external_post_id
            )
            WHERE external_post_id IS NOT NULL
        """)

        conexao.commit()

        print("\n[SUCESSO] Migração concluída!")

    except Exception:

        conexao.rollback()
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    migrar()
