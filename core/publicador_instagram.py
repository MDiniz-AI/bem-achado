import time
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

TOKEN = os.getenv("TOKEN_INSTA")
INSTAGRAM_ID = "17841471638766063"

API_URL = f"https://graph.facebook.com/{INSTAGRAM_ID}"


def requisicao(endpoint, dados):

    if not TOKEN:
        raise RuntimeError("TOKEN_INSTA não encontrado.")

    resposta = requests.post(
        f"{API_URL}/{endpoint}",
        headers={
            "Authorization": f"Bearer {TOKEN}"
        },
        data=dados,
        timeout=60
    )

    resultado = resposta.json()

    if not resposta.ok:
        erro = resultado.get("error", {})
        raise RuntimeError(
            erro.get("message", "Erro na API da Meta.")
        )

    return resultado


def criar_midia(image_url, legenda):

    dados = requisicao(
        "media",
        {
            "image_url": image_url,
            "caption": legenda
        }
    )

    container_id = dados["id"]

    print(f"[OK] Mídia criada: {container_id}")

    return container_id


def publicar_midia(container_id):

    dados = requisicao(
        "media_publish",
        {
            "creation_id": container_id
        }
    )

    media_id = dados["id"]

    print(f"[OK] Publicação realizada: {media_id}")

    return media_id


def publicar_post(image_url, legenda):

    container_id = criar_midia(
        image_url,
        legenda
    )

    aguardar_processamento(container_id)

    return publicar_midia(container_id)


def aguardar_processamento(
    container_id,
    tentativas=30,
    intervalo=5
):

    if not TOKEN:
        raise RuntimeError("TOKEN_INSTA não encontrado.")

    url = f"https://graph.facebook.com/{container_id}"

    for tentativa in range(1, tentativas + 1):

        resposta = requests.get(
            url,
            headers={
                "Authorization": f"Bearer {TOKEN}"
            },
            params={
                "fields": "status_code"
            },
            timeout=30
        )

        dados = resposta.json()

        if not resposta.ok:
            raise RuntimeError(
                dados.get("error", {}).get(
                    "message", "Erro ao consultar mídia."
                )
            )

        status = dados.get("status_code")

        print(
            f"[INFO] Processamento "
            f"{tentativa}/{tentativas}: {status}"
        )

        if status == "FINISHED":
            return True

        if status in ("ERROR", "EXPIRED", "PUBLISHED"):
            raise RuntimeError(
                f"Contêiner indisponível: {status}"
            )

        if tentativa < tentativas:
            time.sleep(intervalo)

    raise TimeoutError(
        "Tempo limite de processamento atingido."
    )


def consultar_container(container_id):

    if not TOKEN:
        raise RuntimeError("TOKEN_INSTA não encontrado.")

    if not container_id or not str(container_id).strip():
        raise ValueError("Identificador do contêiner inválido.")

    url = f"https://graph.facebook.com/{container_id}"

    resposta = requests.get(
        url,
        headers={
            "Authorization": f"Bearer {TOKEN}"
        },
        params={
            "fields": "id,status_code,status"
        },
        timeout=30
    )

    dados = resposta.json()

    if not resposta.ok:
        raise RuntimeError(
            dados.get("error", {}).get(
                "message",
                "Erro ao consultar contêiner."
            )
        )

    return dados