from pathlib import Path
from core.publicador_instagram import (
    criar_midia,
    aguardar_processamento
)
from core.catalogo import listar_ofertas_publicas
from core.gerador_posts import gerar_post
from core.hospedagem import hospedar_imagem


def executar_simulacao():

    print("\n===== PIPELINE BEM ACHADO =====")
    print("[INFO] Modo de simulação ativado.\n")

    ofertas = listar_ofertas_publicas()

    if not ofertas:
        print("[INFO] Nenhuma oferta disponível.")
        return

    oferta = ofertas[0]

    print(f"[OK] Oferta selecionada: {oferta['nome']}")
    print(f"[OK] ID da oferta: {oferta['offer_id']}")

    resultado = gerar_post(
        oferta,
        oferta["offer_id"]
    )

    if not resultado["foto_disponivel"]:
        print("[ERRO] Fotografia indisponível.")
        return

    print("\n[INFO] Enviando imagem de teste ao Cloudinary...")

    imagem_teste = (
        Path(__file__).resolve().parent.parent
        / "static"
        / "teste_instagram.jpg"
    )

    image_url = hospedar_imagem(imagem_teste)

    print(f"[OK] Imagem de teste hospedada: {image_url}")
    
    print("\n[INFO] Criando contêiner no Instagram...")

    container_id = criar_midia(
        image_url,
        "Teste interno de integração Bem Achado."
    )

    print("\n[INFO] Aguardando processamento...")

    aguardar_processamento(container_id)

    print("[OK] Mídia pronta para publicação.")
    print(f"[OK] Container ID: {container_id}")

    print("\n===== RESULTADO DA SIMULAÇÃO =====\n")

    print("Produto:", resultado["produto"])
    print("Imagem gerada localmente:", resultado["arquivo_imagem"])
    print("URL da imagem de teste:", image_url)

    print("\nLEGENDA:\n")
    print(resultado["legenda"])

    print("\n[SUCESSO] Simulação concluída!")
    print("[INFO] Nenhuma publicação realizada.")


if __name__ == "__main__":
    executar_simulacao()
