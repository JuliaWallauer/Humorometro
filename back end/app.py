from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import bcrypt

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return send_from_directory('../front end', 'meu site.index.html')

@app.route('/<path:filename>')
def arquivos(filename):
    return send_from_directory('../front end', filename)

def iniciar_banco():
    conn = sqlite3.connect('banco.db')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            nome  TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS humores (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            humor      TEXT NOT NULL,
            data       TEXT NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    ''')
    
    conn.commit()
    conn.close()

iniciar_banco()

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    dados = request.json
    nome  = dados['nome']
    email = dados['email']
    senha = dados['senha']

    senha_criptografada = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt())

    conn = sqlite3.connect('banco.db')
    conn.execute(
        "INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
        (nome, email, senha_criptografada)
    )
    conn.commit()
    conn.close()

    return jsonify({ 'sucesso': True })

@app.route('/login', methods=['POST'])
def login():
    dados = request.json
    email = dados['email']
    senha = dados['senha']

    conn = sqlite3.connect('banco.db')
    cursor = conn.execute("SELECT senha FROM usuarios WHERE email = ?", (email,))
    usuario = cursor.fetchone()
    conn.close()

    if usuario is None:
        return jsonify({ 'sucesso': False, 'mensagem': 'Email não encontrado! 😾' })

    senha_correta = bcrypt.checkpw(senha.encode('utf-8'), usuario[0])

    if senha_correta:
        return jsonify({ 'sucesso': True })
    else:
        return jsonify({ 'sucesso': False, 'mensagem': 'Senha incorreta! 🙀' })

@app.route('/salvar-humor', methods=['POST'])
def salvar_humor():
    dados = request.json
    usuario_id = dados['usuario_id']
    humor      = dados['humor']
    data       = dados['data']

    conn = sqlite3.connect('banco.db')
    conn.execute(
        "INSERT INTO humores (usuario_id, humor, data) VALUES (?, ?, ?)",
        (usuario_id, humor, data)
    )
    conn.commit()
    conn.close()

    return jsonify({ 'sucesso': True })

@app.route('/historico', methods=['GET'])
def historico():
    usuario_id = request.args.get('usuario_id')

    conn = sqlite3.connect('banco.db')
    cursor = conn.execute(
        "SELECT humor, data FROM humores WHERE usuario_id = ? ORDER BY id DESC",
        (usuario_id,)
    )
    registros = [{ 'humor': row[0], 'data': row[1] } for row in cursor]
    conn.close()

    return jsonify(registros)

if __name__ == '__main__':
    app.run(debug=True)