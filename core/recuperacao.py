from core.publicador_instagram import consultar_container
from core.gerenciador_posts import listar_publicacoes_pendentes


ACOES_RECOMENDADAS = {
    "pending": "Verificar geração do conteúdo.",
    "generated": "Verificar hospedagem da imagem.",
    "uploaded": "Verificar criação do contêiner.",
    "processing": "Consultar processamento na Meta.",
    "publishing": "Confirmar publicação antes de repetir.",
    "failed": "Analisar erro antes de autorizar nova tentativa."
}


def diagnosticar_publicacoes():

    print("\n===== RECUPERAÇÃO BEM ACHADO =====\n")

    publicacoes = listar_publicacoes_pendentes()

    if not publicacoes:
        print("[OK] Nenhuma publicação pendente.")
        return

    for post in publicacoes:

        status = post["status"]

        print(f"Publicação: {post['id']}")
        print(f"Produto: {post['nome_produto']}")
        print(f"Status: {status}")
        print(f"Contêiner: {post['container_id'] or '-'}")
        print(f"Erro: {post['error_message'] or '-'}")

        print(
            f"Ação recomendada: "
            f"{ACOES_RECOMENDADAS.get(status, 'Investigar.')}"
        )

        print("-" * 50)

    print(f"\nTotal de registros: {len(publicacoes)}")


def diagnosticar_container(container_id):

    dados = consultar_container(container_id)

    status = dados.get("status_code")

    acoes = {
        "IN_PROGRESS": "Aguardar processamento.",
        "FINISHED": "Mídia pronta. Avaliar publicação.",
        "PUBLISHED": "Localizar mídia publicada e reconciliar banco.",
        "ERROR": "Investigar erro informado pela Meta.",
        "EXPIRED": "Avaliar criação de novo contêiner."
    }

    return {
        "container_id": container_id,
        "status": status,
        "detalhes": dados.get("status"),
        "acao_recomendada": acoes.get(
            status,
            "Status desconhecido. Investigar manualmente."
        )
    }


if __name__ == "__main__":
    diagnosticar_publicacoes()
