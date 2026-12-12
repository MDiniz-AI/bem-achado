
import sqlite3
from pathlib import Path


# =========================================
# CAMINHOS DO PROJETO
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "bem_achado.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


# =========================================
# CONEXÃO COM O BANCO
# =========================================

def conectar():
    """
    Abre uma conexão com o SQLite,
    configura concorrência e chaves estrangeiras.
    """

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    conexao = sqlite3.connect(
        DATABASE_PATH,
        timeout=5
    )

    conexao.row_factory = sqlite3.Row

    conexao.execute("PRAGMA foreign_keys = ON;")
    conexao.execute("PRAGMA busy_timeout = 5000;")

    return conexao


# =========================================
# INICIALIZAÇÃO DO BANCO
# =========================================

def inicializar_banco():
    """
    Executa o schema.sql e cria as estruturas
    necessárias para o Bem Achado.
    """

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo schema.sql não encontrado: {SCHEMA_PATH}"
        )

    conexao = conectar()

    try:
        # Ativa o modo WAL para melhorar
        # a convivência entre leitores e escritores.
        conexao.execute("PRAGMA journal_mode = WAL;")

        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        conexao.executescript(schema)

        print("Banco de dados inicializado com sucesso!")
        print(f"Local: {DATABASE_PATH}")

    finally:
        conexao.close()


# =========================================
# EXECUÇÃO DIRETA
# =========================================

if __name__ == "__main__":
    inicializar_banco()
