
from datetime import datetime, timezone

from core.gerenciador_posts import (
    reservar_oferta,
    atualizar_post
)

from core.gerador_posts import gerar_post
from core.hospedagem import hospedar_imagem

from core.publicador_instagram import (
    criar_midia,
    aguardar_processamento,
    publicar_midia
)


def executar_publicacao(*, autorizar=False):

    if not autorizar:
        raise RuntimeError(
            "Publicação real não autorizada."
        )

    oferta = reservar_oferta("instagram")

    if oferta is None:
        return None

    post_id = oferta["post_id"]
    status = "pending"

    try:

        resultado = gerar_post(oferta, post_id)

        if not resultado["foto_disponivel"]:
            raise RuntimeError("Fotografia indisponível.")

        legenda = resultado["legenda"]

        atualizar_post(
            post_id,
            status,
            status="generated",
            caption=legenda
        )

        status = "generated"

        image_url = hospedar_imagem(
            resultado["arquivo_imagem"]
        )

        atualizar_post(
            post_id,
            status,
            status="uploaded",
            image_url=image_url
        )

        status = "uploaded"

        container_id = criar_midia(
            image_url,
            legenda
        )

        atualizar_post(
            post_id,
            status,
            status="processing",
            container_id=container_id
        )

        status = "processing"

        aguardar_processamento(container_id)

        atualizar_post(
            post_id,
            status,
            status="publishing"
        )

        status = "publishing"

        media_id = publicar_midia(container_id)

        atualizar_post(
            post_id,
            status,
            status="published",
            external_post_id=media_id,
            published_at=datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%d %H:%M:%S")
        )

        status = "published"

        print(f"[SUCESSO] Publicação concluída: {media_id}")

        return media_id

    except Exception as erro:

        print(f"[ERRO] Publicação {post_id}: {erro}")

        if status == "publishing":

            atualizar_post(
                post_id,
                status,
                error_message=str(erro)
            )

            print(
                "[AVISO] Resultado incerto. "
                "Verificação necessária antes de repetir."
            )

        elif status != "published":

            atualizar_post(
                post_id,
                status,
                status="failed",
                error_message=str(erro)
            )

        raise
