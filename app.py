
import os
import secrets
from urllib.parse import urlencode
from datetime import timedelta
from dotenv import load_dotenv
import json
from pathlib import Path

from flask import Flask, request, session, redirect, render_template

load_dotenv(Path(__file__).resolve().parent / ".env")

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY nao configurada.")

CLIENT_ID = os.environ.get("ML_CLIENT_ID")
REDIRECT_URI = "https://bem-achado.onrender.com/callback"

app.config.update(
    SESSION_COOKIE_SECURE=os.environ.get(
        "SESSION_COOKIE_SECURE", "false"
    ).lower() == "true",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=10),
)


@app.route("/", methods=["GET"])
def inicio():
    return "Bem Achado - servidor de integracao OAuth ativo."


@app.route("/autorizar", methods=["GET"])
def autorizar():
    if not CLIENT_ID:
        return "Client ID nao configurado.", 500

    state = secrets.token_urlsafe(32)

    session.permanent = True
    session["oauth_state"] = state

    parametros = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "state": state,
        "scope": "read",
    }

    url = (
        "https://auth.mercadolivre.com.br/authorization?"
        + urlencode(parametros)
    )

    return redirect(url)


@app.route("/callback", methods=["GET"])
def callback():
    erro = request.args.get("error")
    codigo = request.args.get("code")
    state_recebido = request.args.get("state")
    state_esperado = session.pop("oauth_state", None)

    if erro:
        return "Autorizacao nao concluida.", 400

    if not state_esperado or not state_recebido:
        return "Estado OAuth ausente ou expirado.", 400

    if not secrets.compare_digest(state_esperado, state_recebido):
        return "Estado OAuth invalido.", 400

    if not codigo:
        return "Codigo de autorizacao nao recebido.", 400

    return "State validado. Retorno recebido com sucesso."

@app.route("/ofertas")
def ofertas():
    caminho = (
        Path(__file__).resolve().parent
        / "catalogo_publico.json"
    )

    produtos = []

    if caminho.exists():
        produtos = json.loads(
            caminho.read_text(encoding="utf-8")
        )

    return render_template(
        "ofertas.html",
        produtos=produtos
    )

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=porta)
