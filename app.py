from flask import Flask, jsonify, render_template
from flask_cors import CORS
import random
import json
import os
from datetime import datetime
import threading
import time
from config import OLT_CONFIG, SISTEMA_CONFIG
from olt_integration import criar_conector, OLTParser

app = Flask(__name__)
CORS(app)

# Variável global para o conector OLT
olt_connector = None
olt_parser = OLTParser()

# Classe para representar uma ONU
class ONU:
    def __init__(self, id, nome, serial, sinal_dbm):
        self.id = id
        self.nome = nome
        self.serial = serial
        self.sinal_dbm = sinal_dbm
        self.ultima_atualizacao = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'serial': self.serial,
            'sinal_dbm': round(self.sinal_dbm, 2),
            'ultima_atualizacao': self.ultima_atualizacao,
            'status': self.get_status()
        }
    
    def get_status(self):
        """Retorna o status da ONU baseado no sinal óptico"""
        if self.sinal_dbm > -10.0:
            return 'critico_alto'  # Sinal muito alto (pode indicar problema)
        elif self.sinal_dbm < -25.0:
            return 'critico_baixo'  # Sinal muito baixo (perda de sinal)
        else:
            return 'normal'
    
    def tem_problema(self):
        """Verifica se a ONU está fora do range aceitável"""
        return self.sinal_dbm > -10.0 or self.sinal_dbm < -25.0

# Simulação de dados de ONUs (fallback quando OLT não disponível)
def gerar_onus_simuladas():
    onus = []
    estados = [
        (-8.5, 'critico_alto'),    # Acima de -10.0 dBm
        (-12.5, 'normal'),
        (-15.0, 'normal'),
        (-18.5, 'normal'),
        (-22.0, 'normal'),
        (-27.5, 'critico_baixo'),  # Abaixo de -25.0 dBm
        (-11.0, 'normal'),
        (-30.0, 'critico_baixo'),
        (-9.5, 'critico_alto'),
        (-20.0, 'normal')
    ]
    
    for i, (sinal, _) in enumerate(estados, 1):
        onu = ONU(
            id=i,
            nome=f"ONU-{i:03d}",
            serial=f"SN{i:08d}",
            sinal_dbm=sinal
        )
        onus.append(onu)
    
    return onus

# Armazenar ONUs em memória (em produção, usar banco de dados)
onus = []
ultima_atualizacao_olt = None
erro_conexao_olt = None

def inicializar_conexao_olt():
    """Inicializa conexão com a OLT"""
    global olt_connector, erro_conexao_olt
    
    if SISTEMA_CONFIG['modo_simulacao']:
        onus.extend(gerar_onus_simuladas())
        print("⚠️  Modo SIMULAÇÃO ativado - usando dados simulados")
        return
    
    try:
        print(f"🔌 Conectando com OLT em {OLT_CONFIG['host']}:{OLT_CONFIG['port']}...")
        olt_connector = criar_conector(OLT_CONFIG)
        
        if olt_connector and olt_connector.conectar():
            erro_conexao_olt = None
            atualizar_onus_da_olt()
            print(f"✅ Conectado com sucesso à OLT via {OLT_CONFIG['protocolo'].upper()}")
        else:
            erro_conexao_olt = "Falha ao conectar com a OLT"
            print(f"❌ {erro_conexao_olt} - Usando dados simulados")
            onus.extend(gerar_onus_simuladas())
            
    except Exception as e:
        erro_conexao_olt = f"Erro ao inicializar conexão: {str(e)}"
        print(f"❌ {erro_conexao_olt}")
        onus.extend(gerar_onus_simuladas())

def atualizar_onus_da_olt():
    """Atualiza lista de ONUs a partir da OLT"""
    global onus, ultima_atualizacao_olt, erro_conexao_olt
    
    if SISTEMA_CONFIG['modo_simulacao']:
        return
    
    if not olt_connector:
        erro_conexao_olt = "Conector OLT não inicializado"
        return
    
    try:
        dados_onus = olt_connector.obter_onus()
        
        if dados_onus:
            # Converter dados da OLT para objetos ONU
            onus_atualizadas = []
            
            for idx, dados in enumerate(dados_onus, 1):
                # Adaptar conforme formato retornado pela OLT
                nome = dados.get('nome', dados.get('name', f"ONU-{idx:03d}"))
                serial = dados.get('serial', dados.get('sn', f"SN{idx:08d}"))
                sinal_dbm = dados.get('sinal_dbm', dados.get('signal', dados.get('rx_power', -20.0)))
                
                onu = ONU(
                    id=idx,
                    nome=nome,
                    serial=serial,
                    sinal_dbm=float(sinal_dbm)
                )
                onus_atualizadas.append(onu)
            
            onus.clear()
            onus.extend(onus_atualizadas)
            ultima_atualizacao_olt = datetime.now().isoformat()
            erro_conexao_olt = None
            
        else:
            # Se não retornou dados, pode ser que precise parsear resposta de comando
            # Ou a OLT não retornou dados ainda
            erro_conexao_olt = "Nenhuma ONU retornada pela OLT"
            
    except Exception as e:
        erro_conexao_olt = f"Erro ao atualizar ONUs: {str(e)}"
        print(f"⚠️  {erro_conexao_olt}")

def atualizar_sinais_periodicamente():
    """Thread para atualizar sinais periodicamente"""
    while True:
        time.sleep(OLT_CONFIG['intervalo_atualizacao'])
        if not SISTEMA_CONFIG['modo_simulacao']:
            atualizar_onus_da_olt()

# Inicializar conexão ao iniciar
inicializar_conexao_olt()

# Iniciar thread de atualização periódica
thread_atualizacao = threading.Thread(target=atualizar_sinais_periodicamente, daemon=True)
thread_atualizacao.start()

@app.route('/')
def index():
    """Página principal do dashboard"""
    return render_template('dashboard.html')

@app.route('/api/onus', methods=['GET'])
def get_onus():
    """Retorna todas as ONUs"""
    return jsonify([onu.to_dict() for onu in onus])

@app.route('/api/onus/problemas', methods=['GET'])
def get_onus_com_problemas():
    """Retorna apenas ONUs com problemas de sinal (fora do range -25.0 a -10.0 dBm)"""
    onus_problemas = [onu.to_dict() for onu in onus if onu.tem_problema()]
    return jsonify(onus_problemas)

@app.route('/api/onus/<int:onu_id>', methods=['GET'])
def get_onu_by_id(onu_id):
    """Retorna uma ONU específica por ID"""
    onu = next((o for o in onus if o.id == onu_id), None)
    if onu:
        return jsonify(onu.to_dict())
    return jsonify({'erro': 'ONU não encontrada'}), 404

@app.route('/api/onus/atualizar', methods=['POST'])
def atualizar_sinais():
    """Atualiza os sinais ópticos das ONUs"""
    if SISTEMA_CONFIG['modo_simulacao']:
        # Modo simulação: variar sinais aleatoriamente
        for onu in onus:
            variacao = random.uniform(-1.0, 1.0)
            novo_sinal = onu.sinal_dbm + variacao
            onu.sinal_dbm = novo_sinal
            onu.ultima_atualizacao = datetime.now().isoformat()
    else:
        # Modo real: buscar dados atualizados da OLT
        atualizar_onus_da_olt()
    
    return jsonify({
        'sucesso': True,
        'mensagem': f'{len(onus)} ONUs atualizadas',
        'timestamp': datetime.now().isoformat(),
        'modo': 'simulacao' if SISTEMA_CONFIG['modo_simulacao'] else 'olt_real',
        'erro': erro_conexao_olt
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Retorna estatísticas gerais das ONUs"""
    total = len(onus)
    normais = sum(1 for onu in onus if onu.get_status() == 'normal')
    criticas_alto = sum(1 for onu in onus if onu.get_status() == 'critico_alto')
    criticas_baixo = sum(1 for onu in onus if onu.get_status() == 'critico_baixo')
    
    return jsonify({
        'total_onus': total,
        'normais': normais,
        'criticas_alto': criticas_alto,
        'criticas_baixo': criticas_baixo,
        'com_problemas': criticas_alto + criticas_baixo,
        'timestamp': datetime.now().isoformat(),
        'modo': 'simulacao' if SISTEMA_CONFIG['modo_simulacao'] else 'olt_real',
        'olt_host': OLT_CONFIG['host'] if not SISTEMA_CONFIG['modo_simulacao'] else None,
        'ultima_atualizacao_olt': ultima_atualizacao_olt,
        'erro_conexao': erro_conexao_olt
    })

if __name__ == '__main__':
    import webbrowser
    import threading
    
    def open_browser():
        import time
        time.sleep(1.5)
        webbrowser.open('http://localhost:5000')
    
    threading.Thread(target=open_browser).start()
    print("\n" + "="*50)
    print("🚀 Servidor iniciado!")
    print("📊 Dashboard disponível em: http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)

