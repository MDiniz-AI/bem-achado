
import json
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO
from PIL import ImageOps

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOGO = BASE_DIR / "catalogo_publico.json"
SAIDA = BASE_DIR / "posts_gerados"

LARGURA = 1080
ALTURA = 1350

VINHO = "#722F37"
CREME = "#FFF8ED"
BRANCO = "#FFFFFF"
TEXTO = "#302326"


def fonte(tamanho, negrito=False):
    arquivo = "arialbd.ttf" if negrito else "arial.ttf"

    try:
        return ImageFont.truetype(arquivo, tamanho)
    except OSError:
        return ImageFont.load_default(size=tamanho)


def texto_ajustado(draw, texto, largura, tamanho,
                   negrito=False, max_linhas=4):

    for tam in range(tamanho, 15, -2):
        f = fonte(tam, negrito)
        linhas = []
        linha = ""

        for palavra in texto.split():
            teste = f"{linha} {palavra}".strip()

            if draw.textlength(teste, font=f) <= largura:
                linha = teste
            else:
                if linha:
                    linhas.append(linha)
                linha = palavra

        if linha:
            linhas.append(linha)

        if (
            len(linhas) <= max_linhas
            and all(
                draw.textlength(l, font=f) <= largura
                for l in linhas
            )
        ):
            return "\n".join(linhas), f

    return textwrap.shorten(
        texto, width=100, placeholder="..."
    ), fonte(20, negrito)

def carregar_foto(url):
    if not url:
        return None

    try:
        resposta = requests.get(
            url,
            timeout=15
        )

        resposta.raise_for_status()

        foto = Image.open(
            BytesIO(resposta.content)
        )

        foto = ImageOps.exif_transpose(foto)
        foto = foto.convert("RGBA")

        foto.thumbnail(
            (900, 590),
            Image.Resampling.LANCZOS
        )

        return foto

    except Exception as erro:
        print(f"[AVISO] Foto indisponível: {erro}")
        return None


def gerar_post(produto, numero):
    
    SAIDA.mkdir(parents=True, exist_ok=True)

    nome = produto["nome"]
    categoria = produto.get("categoria") or "Achados"
    descricao = produto.get("descricao") or ""
    problema = produto.get("problema_resolvido") or ""
    plataforma = produto.get("plataforma") or ""
    link = produto["affiliate_url"]
    image_url = produto.get("image_url")

    imagem = Image.new(
        "RGB", (LARGURA, ALTURA), CREME
    )

    draw = ImageDraw.Draw(imagem)

    
    # CABEÇALHO
    draw.rectangle(
        (0, 0, LARGURA, 140),
        fill=VINHO
    )

    draw.text(
        (540, 48),
        "BEM ACHADO",
        font=fonte(58, True),
        fill=BRANCO,
        anchor="mm"
    )

    draw.text(
        (540, 105),
        "Achados que facilitam sua vida",
        font=fonte(26),
        fill=CREME,
        anchor="mm"
    )

    # CATEGORIA
    categoria_texto, f = texto_ajustado(
        draw, categoria.upper(), 920, 30, True, 1
    )

    draw.text(
        (540, 180),
        categoria_texto,
        font=f,
        fill=VINHO,
        anchor="mm"
    )

    # ÁREA DA FOTOGRAFIA
    draw.rounded_rectangle(
        (50, 220, 1030, 850),
        radius=30,
        fill=BRANCO
    )

    foto = carregar_foto(image_url)

    if foto is not None:

        x = (LARGURA - foto.width) // 2
        y = 220 + (630 - foto.height) // 2

        imagem.paste(foto, (x, y), foto)

        print("[OK] Fotografia carregada.")

    else:
        draw.text(
            (540, 535),
            "Imagem indisponível",
            font=fonte(35),
            fill=VINHO,
            anchor="mm"
        )

    # NOME DO PRODUTO
    titulo, f = texto_ajustado(
        draw, nome, 940, 48, True, 2
    )

    draw.multiline_text(
        (540, 930),
        titulo,
        font=f,
        fill=TEXTO,
        anchor="mm",
        align="center",
        spacing=6
    )

    # BENEFÍCIO
    beneficio, f = texto_ajustado(
        draw,
        problema or descricao or nome,
        920,
        34,
        False,
        2
    )

    draw.multiline_text(
        (540, 1040),
        beneficio,
        font=f,
        fill=TEXTO,
        anchor="mm",
        align="center",
        spacing=6
    )

    # CHAMADA PARA AÇÃO
    draw.rounded_rectangle(
        (70, 1120, 1010, 1230),
        radius=30,
        fill=VINHO
    )

    draw.text(
        (540, 1175),
        "CONFIRA O LINK NA BIO",
        font=fonte(42, True),
        fill=BRANCO,
        anchor="mm"
    )

    # TRANSPARÊNCIA PUBLICITÁRIA
    draw.text(
        (540, 1290),
        "Publicidade | Link de afiliado",
        font=fonte(27),
        fill=TEXTO,
        anchor="mm"
    )

    # SALVAR ARTE
    arquivo_imagem = SAIDA / f"post_{numero:03d}.jpg"

    imagem.save(
        arquivo_imagem,
        format="JPEG",
        quality=95,
        optimize=True
    )

    # INSTAGRAM
    legenda = (
        f"🔎 BEM ACHADO DO DIA\n\n"
        f"{nome}\n\n"
        f"{descricao}\n\n"
        f"💡 {problema}\n\n"
        f"🛒 Disponível no {plataforma}.\n"
        f"Confira na nossa vitrine pelo link da bio.\n\n"
        f"Publicidade: podemos receber comissão "
        f"pelas compras realizadas através dos nossos links.\n\n"
        f"#BemAchado #Achadinhos #Utilidade"
    )

    (SAIDA / f"post_{numero:03d}_legenda.txt").write_text(
        legenda,
        encoding="utf-8"
    )

    # WHATSAPP E TELEGRAM
    mensagem = (
        f"🔎 BEM ACHADO DO DIA\n\n"
        f"{nome}\n\n"
        f"{descricao}\n\n"
        f"💡 {problema}\n\n"
        f"🛒 Confira a oferta:\n{link}\n\n"
        f"Publicidade | Link de afiliado"
    )

    (SAIDA / f"post_{numero:03d}_mensagem.txt").write_text(
        mensagem,
        encoding="utf-8"
    )

    print(f"[OK] Post gerado: {nome}")
    
    return {
        "produto": nome,
        "arquivo_imagem": arquivo_imagem,
        "legenda": legenda,
        "mensagem": mensagem,
        "affiliate_url": link,
        "foto_disponivel": foto is not None
    }

def main():

    SAIDA.mkdir(parents=True, exist_ok=True)

    with CATALOGO.open(encoding="utf-8") as arquivo:
        produtos = json.load(arquivo)

    if isinstance(produtos, dict):
        produtos = produtos.get("produtos", [produtos])

    print("\n===== GERADOR DE POSTS BEM ACHADO =====\n")

    for numero, produto in enumerate(produtos, start=1):
        gerar_post(produto, numero)

    print(f"\n[SUCESSO] {len(produtos)} posts gerados.")
    print(f"Arquivos disponíveis em: {SAIDA}")


if __name__ == "__main__":
    main()