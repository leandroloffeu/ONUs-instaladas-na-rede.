# Guia de Integração com OLT

Este documento explica como configurar a integração do sistema com sua OLT real.

## Configuração Básica

### 1. Arquivo de Configuração

Crie um arquivo `.env` na raiz do projeto com as seguintes configurações:

```env
OLT_HOST=10.135.16.114
OLT_PORT=161
OLT_PROTOCOLO=snmp
OLT_SNMP_COMMUNITY=public
OLT_USERNAME=admin
OLT_PASSWORD=admin1234
OLT_TIPO=generic
MODO_SIMULACAO=false
```

### 2. Protocolos Suportados

O sistema suporta múltiplos protocolos para comunicação com a OLT:

#### SNMP (Recomendado)
```env
OLT_PROTOCOLO=snmp
OLT_PORT=161
OLT_SNMP_COMMUNITY=sua_community
OLT_SNMP_VERSION=2
```

#### Telnet
```env
OLT_PROTOCOLO=telnet
OLT_PORT=23
OLT_USERNAME=usuario
OLT_PASSWORD=senha
```

#### SSH
```env
OLT_PROTOCOLO=ssh
OLT_PORT=22
OLT_USERNAME=usuario
OLT_PASSWORD=senha
```

#### REST API
```env
OLT_PROTOCOLO=rest
OLT_PORT=80
OLT_USERNAME=usuario
OLT_PASSWORD=senha
```

### 3. Tipos de OLT

O sistema reconhece diferentes fabricantes:

- `huawei` - Para equipamentos Huawei
- `zte` - Para equipamentos ZTE
- `fiberhome` - Para equipamentos Fiberhome
- `generic` - Genérico (padrão)

### 4. Configuração por Variáveis de Ambiente

Você pode configurar diretamente no sistema ou usar o arquivo `.env`:

```bash
# Windows PowerShell
$env:OLT_HOST="10.135.16.114"
$env:OLT_PROTOCOLO="snmp"
$env:MODO_SIMULACAO="false"

# Linux/Mac
export OLT_HOST=10.135.16.114
export OLT_PROTOCOLO=snmp
export MODO_SIMULACAO=false
```

## Implementação Específica por Fabricante

### Huawei

Para OLTs Huawei, configure:
```env
OLT_TIPO=huawei
OLT_PROTOCOLO=telnet
```

Comandos comuns:
- `display ont info summary all`
- `display ont optical-info`

### ZTE

Para OLTs ZTE:
```env
OLT_TIPO=zte
OLT_PROTOCOLO=ssh
```

Comandos comuns:
- `show onu state`
- `show pon onu optical-info`

### Fiberhome

Para OLTs Fiberhome:
```env
OLT_TIPO=fiberhome
OLT_PROTOCOLO=telnet
```

## Personalização de Parsers

O arquivo `olt_integration.py` contém parsers genéricos. Para implementar parsing específico da sua OLT:

1. Edite o método `obter_onus()` no conector apropriado
2. Adicione parsing específico na classe `OLTParser`
3. Ajuste o formato de dados retornado para incluir:
   - `nome` ou `name`
   - `serial` ou `sn`
   - `sinal_dbm` ou `signal` ou `rx_power`

## Solução de Problemas

### Erro de Conexão

1. Verifique se o IP da OLT está correto
2. Teste conectividade: `ping 10.135.16.114`
3. Verifique se a porta está aberta
4. Confirme credenciais de acesso

### Sem Dados de ONUs

1. Verifique os logs do servidor
2. Teste manualmente o protocolo (SNMP, Telnet, SSH)
3. Ajuste os OIDs SNMP ou comandos CLI conforme necessário
4. Verifique permissões de acesso

### Modo Simulação

Se houver problemas, ative o modo simulação temporariamente:
```env
MODO_SIMULACAO=true
```

## Testes

Para testar a conexão:

```python
from config import OLT_CONFIG
from olt_integration import criar_conector

connector = criar_conector(OLT_CONFIG)
if connector.conectar():
    print("Conexão OK!")
    onus = connector.obter_onus()
    print(f"ONUs encontradas: {len(onus)}")
else:
    print("Falha na conexão")
```

## Suporte

Para implementações específicas da sua OLT, você pode:
1. Ajustar os parsers em `olt_integration.py`
2. Adicionar novos métodos de parsing
3. Configurar OIDs SNMP específicos
4. Personalizar comandos CLI

