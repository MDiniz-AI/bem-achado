
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

TOKEN = os.getenv("TOKEN_INSTA")


def testar_conexao():

    if not TOKEN:
        print("[ERRO] TOKEN_INSTA não encontrado.")
        return

    resposta = requests.get(
        "https://graph.facebook.com/17841471638766063",
        params={
            "fields": "id,username,media_count",
            "access_token": TOKEN
        },
        timeout=30
    )

    dados = resposta.json()
    
    print(dados)

    if resposta.ok:
        print("[SUCESSO] Instagram conectado!")
        print("Usuario:", dados.get("username"))
        print("ID:", dados.get("id"))
    else:
        erro = dados.get("error", {})
        print("[ERRO] Falha na conexao.")
        print("Codigo:", erro.get("code"))
        print("Mensagem:", erro.get("message"))


if __name__ == "__main__":
    testar_conexao()
