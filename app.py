
from flask import Flask, request

app = Flask(__name__)


@app.route("/", methods=["GET"])
def inicio():
    return "Bem Achado - servidor de integracao OAuth ativo."


@app.route("/callback", methods=["GET"])
def callback():
    erro = request.args.get("error")
    codigo = request.args.get("code")

    if erro:
        return "Autorizacao nao concluida.", 400

    if not codigo:
        return "Callback acessado, mas nenhum codigo foi recebido.", 400

    return "Retorno do Mercado Livre recebido com sucesso. Pode fechar esta pagina."


if __name__ == "__main__":
    import os

    porta = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=porta)
