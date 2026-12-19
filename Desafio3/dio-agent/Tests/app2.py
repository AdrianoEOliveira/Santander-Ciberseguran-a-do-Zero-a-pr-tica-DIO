
from flask import Flask, request, redirect, session, render_template_string
import sqlite3

app = Flask(__name__)

# VULNERABILIDADE: chave secreta previsível
app.secret_key = "123456"

DATABASE = "usuarios.db"


# Inicialização do banco
def init_db():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()


# Página inicial
@app.route("/")
def index():
    if "username" in session:
        return f"""
            <h1>Bem-vindo, {session['username']}!</h1>
            <a href="/logout">Sair</a>
        """

    return """
        <h1>Laboratório de Segurança</h1>
        <a href="/login">Login</a><br>
        <a href="/register">Registrar</a>
    """


# Registro de usuários
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        try:
            # VULNERABILIDADE: senha armazenada em texto puro
            cursor.execute(
                f"INSERT INTO usuarios (username, password) "
                f"VALUES ('{username}', '{password}')"
            )

            conn.commit()
            mensagem = "Usuário registrado com sucesso!"

        except sqlite3.Error as e:
            mensagem = f"Erro: {e}"

        conn.close()

        return mensagem

    return """
        <h1>Registro</h1>

        <form method="POST">
            Usuário: <input name="username"><br><br>
            Senha: <input name="password" type="password"><br><br>

            <button type="submit">Registrar</button>
        </form>

        <a href="/">Voltar</a>
    """


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        # VULNERABILIDADE: SQL Injection
        query = (
            f"SELECT * FROM usuarios "
            f"WHERE username = '{username}' "
            f"AND password = '{password}'"
        )

        try:
            cursor.execute(query)
            user = cursor.fetchone()

        except sqlite3.Error as e:
            conn.close()
            return f"Erro SQL: {e}"

        conn.close()

        if user:
            session["username"] = user[1]
            return redirect("/")

        return "Usuário ou senha incorretos!"

    return """
        <h1>Login</h1>

        <form method="POST">
            Usuário: <input name="username"><br><br>
            Senha: <input name="password" type="password"><br><br>

            <button type="submit">Entrar</button>
        </form>

        <a href="/">Voltar</a>
    """


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    init_db()

    # Restrito à máquina local
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
