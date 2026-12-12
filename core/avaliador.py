
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "bem_achado.db"

# Pesos configuráveis
PESOS = {
    "demanda": 30,
    "comissao": 25,
    "visual": 20,
    "avaliacao": 15,
    "desconto": 10,
}


def limitar(valor, minimo=0, maximo=100):
    return max(minimo, min(valor, maximo))


def pontuar_demanda(vendas):
    if vendas is None:
        return None
    return limitar((vendas / 1000) * 100)


def pontuar_comissao(taxa):
    if taxa is None:
        return None
    return limitar((taxa / 20) * 100)


def pontuar_visual(nota):
    if nota is None:
        return None
    return limitar((nota / 5) * 100)


def pontuar_avaliacao(nota):
    if nota is None:
        return None
    return limitar((nota / 5) * 100)


def pontuar_desconto(desconto):
    if desconto is None:
        return None
    return limitar((desconto / 50) * 100)


def calcular_pontuacao(produto):
    criterios = {
        "demanda": pontuar_demanda(produto["sales"]),
        "comissao": pontuar_comissao(
            produto["commission_rate"]
        ),
        "visual": pontuar_visual(produto["visual_score"]),
        "avaliacao": pontuar_avaliacao(produto["rating"]),
        "desconto": pontuar_desconto(
            produto["discount_rate"]
        ),
    }

    pontos_disponiveis = 0
    peso_disponivel = 0
    peso_total = sum(PESOS.values())
    dados_ausentes = []

    for criterio, nota in criterios.items():
        peso = PESOS[criterio]

        if nota is None:
            dados_ausentes.append(criterio)
            continue

        pontos_disponiveis += nota * peso
        peso_disponivel += peso

    cobertura = round(
        (peso_disponivel / peso_total) * 100,
        2
    )

    if peso_disponivel == 0:
        pontuacao_parcial = None
        pontuacao_final = None
    else:
        pontuacao_parcial = round(
            pontos_disponiveis / peso_disponivel,
            2
        )

        pontuacao_final = round(
            pontos_disponiveis / peso_total,
            2
        )

    return {
        "pontuacao": pontuacao_final,
        "pontuacao_parcial": pontuacao_parcial,
        "pontuacao_final": pontuacao_final,
        "criterios": criterios,
        "dados_ausentes": dados_ausentes,
        "cobertura": cobertura,
    }


def avaliar_oportunidades():
    conexao = sqlite3.connect(DATABASE_PATH)
    conexao.row_factory = sqlite3.Row

    try:
        produtos = conexao.execute(
            """
            SELECT *
            FROM v_top_opportunities
            """
        ).fetchall()

        resultados = []

        for produto in produtos:
            avaliacao = calcular_pontuacao(produto)

            resultado = dict(produto)
            resultado.update(avaliacao)

            resultados.append(resultado)

        resultados.sort(
            key=lambda item: (
                item["pontuacao_final"] is not None,
                item["pontuacao_final"] or 0,
                item["cobertura"]
            ),
            reverse=True
        )

        return resultados

    finally:
        conexao.close()


if __name__ == "__main__":
    oportunidades = avaliar_oportunidades()

    if not oportunidades:
        print("Nenhuma oportunidade encontrada.")

    else:
        print("\n===== RANKING BEM ACHADO =====\n")

        for posicao, item in enumerate(
            oportunidades, start=1
        ):
            print(f"{posicao}. {item['product_name']}")

            if item["pontuacao_final"] is None:
                print("   Pontuação: dados insuficientes")

            else:
                print(
                    f"   Pontuação final: "
                    f"{item['pontuacao_final']}/100"
                )

                print(
                    f"   Pontuação parcial: "
                    f"{item['pontuacao_parcial']}/100"
                )

            print(f"   Cobertura: {item['cobertura']}%")

            if item["dados_ausentes"]:
                print(
                    "   Dados ausentes: "
                    + ", ".join(item["dados_ausentes"])
                )

            print()
