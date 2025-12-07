from flask import Flask, render_template_string, redirect, url_for
import requests
import socketio
import time

app = Flask(__name__)

# --- SUA NOVA CONFIGURAÇÃO (Conta leandro201) ---
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJkYXRhIjp7ImlkIjoiNjkyYjVkZWIyNTAxODExNTJkMDZiNzY0IiwidXNlcm5hbWUiOiJsZWFuZHJvMjAxIiwiZW1haWwiOiJ6ZW5lYjM5MDlAdW9yYWsuY29tIiwiY3JlYXRlZEF0IjoiMjAyNS0xMS0yOVQyMDo1NjoxMS45MThaIiwiZmluZ2VyX3ByaW50IjoiZmExNTQzNDUtNjZiMi00ZGFmLTk3ZmEtZTdjYTcyNjNlYzFhIn0sImlhdCI6MTc2NTEwNjM2MywiZXhwIjoxNzY1MzY1NTYzfQ.rc0bEYrGAbl99FNgsdzQGGSCkZei-ab-G-seS8YZDWw"

# URL do WebSocket (O "Telefone")
SOCKET_URL = f"https://systemapibackend.dreamslatam.com?token={AUTH_TOKEN}"
# URL da API (Para ler dados)
API_URL = "https://systemapibackend.dreamslatam.com/auth/auth"

# HTML DO SITE (Visual)
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Painel Rush Store</title>
    <meta http-equiv="refresh" content="10"> <style>
        body { font-family: 'Segoe UI', sans-serif; background-color: #121212; color: white; text-align: center; padding: 50px; }
        .box { background: #1e1e1e; padding: 30px; border-radius: 15px; display: inline-block; width: 400px; box-shadow: 0 4px 15px rgba(0,0,0,0.5); }
        .btn { padding: 15px 30px; font-size: 18px; border: none; border-radius: 8px; cursor: pointer; margin: 10px; width: 80%; font-weight: bold; transition: 0.3s; }
        .ligar { background-color: #00e676; color: black; }
        .ligar:hover { background-color: #00c853; }
        .desligar { background-color: #ff1744; color: white; }
        .desligar:hover { background-color: #d50000; }
        input { width: 90%; padding: 12px; margin: 5px; background: #333; border: 1px solid #555; color: white; border-radius: 5px; text-align: center; }
        .status-badge { padding: 5px 10px; border-radius: 5px; font-weight: bold; }
    </style>
</head>
<body>
    <h1>☁️ Painel de Controle - Rush Store</h1>
    
    <div class="box">
        <h3>Status: <span class="status-badge" style="background-color: {{ cor }}">{{ status }}</span></h3>
        
        {% if status == 'RUNNING' %}
            <p>✅ Máquina Online</p>
            <label>IP de Conexão:</label>
            <input type="text" value="{{ ip }}" readonly onclick="this.select()">
            <label>Senha:</label>
            <input type="text" value="{{ senha }}" readonly onclick="this.select()">
            
            <form action="/desligar" method="post">
                <button type="submit" class="btn desligar">🛑 DESLIGAR MÁQUINA</button>
            </form>
        {% else %}
            <p>⚠️ A máquina está desligada.</p>
            <form action="/ligar" method="post">
                <button type="submit" class="btn ligar">⚡ LIGAR MÁQUINA</button>
            </form>
        {% endif %}
        
        <br><small>Atualizando status automaticamente...</small>
    </div>
</body>
</html>
"""

# Função que conecta no WebSocket só pra mandar o comando
def enviar_comando_socket(comando):
    try:
        sio = socketio.Client()
        sio.connect(SOCKET_URL, transports=['websocket'])
        print(f"🔌 Conectado! Enviando: {comando}")
        
        sio.emit(comando)
        time.sleep(1) # Espera 1 segundinho pra garantir
        
        sio.disconnect()
        print("✅ Comando enviado com sucesso.")
        return True
    except Exception as e:
        print(f"❌ Erro no Socket: {e}")
        return False

@app.route('/')
def index():
    # Lê o status via HTTP (Link normal)
    headers = {
        "Authorization": "Bearer " + AUTH_TOKEN,
        "User-Agent": "Mozilla/5.0"
    }
    try:
        response = requests.get(API_URL, headers=headers)
        if response.status_code == 200:
            dados = response.json()
            maquina = dados.get("instance_data", {})
            status = maquina.get("status", "OFFLINE")
            
            ip = maquina.get("publicIp", "")
            senha = maquina.get("password", "")
            
            cor = "#00e676" if status == "RUNNING" else "#ff1744"
            return render_template_string(HTML_PAGE, status=status, ip=ip, senha=senha, cor=cor)
        return f"Erro na API: {response.status_code}"
    except Exception as e:
        return f"Erro: {e}"

@app.route('/ligar', methods=['POST'])
def ligar():
    enviar_comando_socket('start_vm')
    return redirect(url_for('index'))

@app.route('/desligar', methods=['POST'])
def desligar():
    enviar_comando_socket('stop_vm')
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Roda o site acessível em http://localhost:5000
    print("🚀 Site rodando! Acesse: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000)
