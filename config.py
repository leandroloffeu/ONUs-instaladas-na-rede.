"""
Configurações para conexão com a OLT
"""
import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv é opcional

# Configurações da OLT
OLT_CONFIG = {
    'host': os.getenv('OLT_HOST', '10.135.16.114'),
    'port': int(os.getenv('OLT_PORT', '161')),  # Porta SNMP padrão
    'protocolo': os.getenv('OLT_PROTOCOLO', 'snmp'),  # snmp, telnet, ssh, rest
    
    # Credenciais SNMP
    'snmp_community': os.getenv('OLT_SNMP_COMMUNITY', 'public'),
    'snmp_version': int(os.getenv('OLT_SNMP_VERSION', '2')),  # 1, 2, 3
    
    # Credenciais Telnet/SSH
    'username': os.getenv('OLT_USERNAME', 'admin'),
    'password': os.getenv('OLT_PASSWORD', 'admin'),
    
    # Configurações de conexão
    'timeout': int(os.getenv('OLT_TIMEOUT', '10')),
    'retries': int(os.getenv('OLT_RETRIES', '3')),
    
    # Tipo de OLT (huawei, zte, fiberhome, generic)
    'tipo_olt': os.getenv('OLT_TIPO', 'generic').lower(),
    
    # Intervalo de atualização (segundos)
    'intervalo_atualizacao': int(os.getenv('OLT_INTERVALO', '30')),
}

# Configurações do sistema
SISTEMA_CONFIG = {
    'sinal_minimo': -25.0,  # dBm
    'sinal_maximo': -10.0,  # dBm
    'modo_simulacao': os.getenv('MODO_SIMULACAO', 'false').lower() == 'true',
}

