
from avaliador import avaliar_oportunidades


def formatar_moeda(valor):
    if valor is None:
        return "Não informado"

    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_relatorio():
    oportunidades = avaliar_oportunidades()

    print("\n" + "=" * 55)
    print("             BEM ACHADO - RELATÓRIO")
    print("=" * 55)

    if not oportunidades:
        print("\nNenhum produto cadastrado.")
        return

    for posicao, produto in enumerate(oportunidades, start=1):
        print(f"\n{posicao}. {produto['product_name']}")
        print("-" * 55)

        pontuacao = produto["pontuacao"]

        if pontuacao is None:
            print("Pontuação: Dados insuficientes")
        else:
            print(f"Pontuação: {pontuacao}/100")

        print(f"Cobertura: {produto['cobertura']}%")
        print(f"Categoria: {produto.get('category') or 'Não informada'}")
        print(f"Situação: {produto.get('status') or 'Não informada'}")

        print("\nOFERTA")
        print(f"Plataforma: {produto.get('platform') or 'Não informada'}")
        print(f"Preço mínimo: {formatar_moeda(produto.get('price_min'))}")
        print(f"Preço máximo: {formatar_moeda(produto.get('price_max'))}")
        print(f"Comissão: {formatar_moeda(produto.get('commission_amount'))}")

        taxa = produto.get("commission_rate")
        print(
            f"Taxa de comissão: {taxa}%"
            if taxa is not None
            else "Taxa de comissão: Não informada"
        )

        print(f"Vendas: {produto.get('sales') or 0}")
        print(f"Avaliação: {produto.get('rating') or 'Não informada'}")
        print(f"Potencial visual: {produto.get('visual_score') or 'Não informado'}")
        print(f"Desconto: {produto.get('discount_rate') or 'Não informado'}")

        ausentes = produto.get("dados_ausentes", [])

        if ausentes:
            print("\nDados ausentes:", ", ".join(ausentes))

    print("\n" + "=" * 55)
    print("Fim do relatório.")
    print("=" * 55)


if __name__ == "__main__":
    gerar_relatorio()
