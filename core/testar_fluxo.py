
from cadastro import (
    cadastrar_produto,
    cadastrar_oferta,
    registrar_snapshot
)

from avaliador import avaliar_oportunidades


# 1. Cadastrar produto
produto = cadastrar_produto(
    nome="Fone Bluetooth Teste",
    categoria="Eletrônicos",
    descricao="Produto fictício para teste do sistema.",
    problema_resolvido="Ouvir música sem fios.",
    potencial_visual=4
)

print("\nProduto:", produto)


# 2. Cadastrar oferta
oferta_id = cadastrar_oferta(
    produto_id=produto["id"],
    plataforma="teste",
    external_id="produto-teste-001",
    product_url="https://example.com/produto-teste"
)

print("Oferta ID:", oferta_id)


# 3. Registrar histórico
snapshot_id = registrar_snapshot(
    oferta_id=oferta_id,
    preco_min=89.90,
    preco_max=89.90,
    comissao_taxa=15,
    comissao_valor=13.48,
    vendas=250,
    avaliacao=4.7,
    desconto=20
)

print("Snapshot ID:", snapshot_id)


# 4. Avaliar oportunidades
print("\n===== RESULTADO DA AVALIAÇÃO =====")

resultados = avaliar_oportunidades()

for item in resultados:
    if item["product_id"] == produto["id"]:
        print("Produto:", item["product_name"])
        print("Pontuação:", item["pontuacao"])
        print("Cobertura:", item["cobertura"], "%")
        print("Dados ausentes:", item["dados_ausentes"])
        break
else:
    print("Produto não encontrado no ranking.")
