import sqlite3


def fazer_login(usuario, senha):
    """Autentica um usuário com consulta parametrizada.

    Os valores recebidos são sempre tratados como dados, nunca como parte
    do comando SQL. Isso impede que caracteres como ', -- ou UNION alterem
    a estrutura da consulta.
    """
    conexao = sqlite3.connect("banco_de_dados.db")
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT id FROM usuarios WHERE username = ? AND password = ?",
            (usuario, senha),
        )
        resultado = cursor.fetchone()
    finally:
        conexao.close()

    if resultado:
        return "Acesso Permitido!"
    return "Acesso Negado."