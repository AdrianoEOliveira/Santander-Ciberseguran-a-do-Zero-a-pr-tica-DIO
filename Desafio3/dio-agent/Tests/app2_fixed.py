import hmac
import os
import secrets
import sqlite3
from datetime import timedelta

from flask import Flask, redirect, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# A chave secreta assina a sessao. Ela nao pode estar no codigo-fonte.
secret_key = os.environ.get("SECRET_KEY", "")
if len(secret_key) < 32:
    raise RuntimeError(
        "Defina a variavel SECRET_KEY com pelo menos 32 caracteres aleatorios. "
        "Exemplo: python -c \"import secrets; print(secrets.token_hex(32))\""
    )
app.secret_key = secret_key

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # Ative quando a aplicacao estiver servindo por HTTPS.
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "0") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
)

DATABASE = os.environ.get("DATABASE", "usuarios.db")


def init_db():
    conn = sqlite3.connect(DATABASE)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_hex(32)
        session["csrf_token"] = token
    return token


def validar_csrf():
    token = request.form.get("csrf_token", "")
    esperado = session.get("csrf_token", "")
    return bool(esperado) and hmac.compare_digest(token.encode(), esperado.encode())


# Hash ficticio para equalizar o tempo de resposta quando o usuario nao existe.
_HASH_FICTICIO = generate_password_hash("senha-ficticia-nao-usada")


def senha_valida(hash_armazenado, senha_digitada):
    try:
        return check_password_hash(hash_armazenado, senha_digitada)
    except (ValueError, TypeError):
        return False


@app.route("/")
def index():
    if "username" in session:
        return render_template_string(
            "<h1>Bem-vindo, {{ username|e }}!</h1>"
            '<form method="POST" action="/logout">'
            '<input type="hidden" name="csrf_token" value="{{ csrf_token }}">'
            '<button type="submit">Sair</button></form>',
            username=session["username"],
            csrf_token=csrf_token(),
        )

    return render_template_string(
        """
        <h1>Laboratorio de Seguranca</h1>
        <a href="/login">Login</a><br>
        <a href="/register">Registrar</a>
        """,
        csrf_token=csrf_token(),
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if not validar_csrf():
            return "Requisicao invalida.", 400

        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        if not (3 <= len(username) <= 50 and 8 <= len(password) <= 128):
            return "Usuario deve ter 3-50 caracteres e senha 8-128.", 400

        conn = sqlite3.connect(DATABASE)
        try:
            # Senha guardada como hash, nunca em texto puro.
            conn.execute(
                "INSERT INTO usuarios (username, password) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return "Usuario ja existe.", 409
        except sqlite3.Error:
            app.logger.exception("Erro ao registrar usuario")
            return "Nao foi possivel concluir o registro.", 500
        finally:
            conn.close()

        return redirect("/login")

    return render_template_string(
        """
        <h1>Registro</h1>
        <form method="POST">
            <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
            Usuario: <input name="username"><br><br>
            Senha: <input name="password" type="password"><br><br>
            <button type="submit">Registrar</button>
        </form>
        <a href="/">Voltar</a>
        """,
        csrf_token=csrf_token(),
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not validar_csrf():
            return "Requisicao invalida.", 400

        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        try:
            # Consulta parametrizada: o valor nunca vira parte do SQL.
            row = conn.execute(
                "SELECT id, username, password FROM usuarios WHERE username = ?",
                (username,),
            ).fetchone()
        except sqlite3.Error:
            app.logger.exception("Erro ao autenticar")
            return "Usuario ou senha incorretos!", 401
        finally:
            conn.close()

        if row is None:
            # Executa o hash tambem sem usuario para nao revelar existencia por tempo.
            check_password_hash(_HASH_FICTICIO, password)
            senha_ok = False
        else:
            senha_ok = senha_valida(row["password"], password)

        if senha_ok:
            session.clear()
            session["username"] = row["username"]
            session.permanent = True
            return redirect("/")

        return "Usuario ou senha incorretos!", 401

    return render_template_string(
        """
        <h1>Login</h1>
        <form method="POST">
            <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
            Usuario: <input name="username"><br><br>
            Senha: <input name="password" type="password"><br><br>
            <button type="submit">Entrar</button>
        </form>
        <a href="/">Voltar</a>
        """,
        csrf_token=csrf_token(),
    )


@app.route("/logout", methods=["POST"])
def logout():
    if not validar_csrf():
        return "Requisicao invalida.", 400
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)