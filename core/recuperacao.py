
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


if __name__ == "__main__":
    diagnosticar_publicacoes()
