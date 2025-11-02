# Sistema de Monitoramento de ONUs

Sistema para identificar e monitorar o sinal óptico das ONUs (Optical Network Units) instaladas na rede.

## Características

- **Monitoramento em Tempo Real**: Verifica continuamente o sinal óptico de todas as ONUs
- **Alertas Automáticos**: Identifica ONUs com sinal fora do range aceitável:
  - **Crítico Alto**: Sinal acima de -10.0 dBm
  - **Crítico Baixo**: Sinal abaixo de -25.0 dBm
- **Dashboard Visual**: Interface moderna e responsiva para visualização das ONUs
- **Estatísticas**: Painel com estatísticas gerais da rede

## Requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

## Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Execução

1. Inicie o servidor:
```bash
python app.py
```

2. Acesse o dashboard no navegador:
```
http://localhost:5000
```

## Funcionalidades

### API Endpoints

- `GET /api/onus` - Lista todas as ONUs
- `GET /api/onus/problemas` - Lista apenas ONUs com problemas de sinal
- `GET /api/onus/<id>` - Retorna uma ONU específica
- `GET /api/stats` - Retorna estatísticas gerais
- `POST /api/onus/atualizar` - Simula atualização dos sinais ópticos

### Dashboard

- Visualização de todas as ONUs ou apenas as com problemas
- Cards coloridos indicando o status de cada ONU
- Atualização manual ou automática dos dados
- Estatísticas em tempo real

## Critérios de Alerta

- **Normal**: Sinal entre -25.0 dBm e -10.0 dBm
- **Crítico Alto**: Sinal acima de -10.0 dBm (vermelho/laranja)
- **Crítico Baixo**: Sinal abaixo de -25.0 dBm (vermelho)

## Integração com OLT Real

O sistema suporta integração com OLT real no servidor **10.135.16.114** (ou qualquer outro endereço).

### Configuração Rápida

1. Crie um arquivo `.env` na raiz do projeto (veja `config_exemplo.txt`)

2. Configure as credenciais da sua OLT:
```env
OLT_HOST=10.135.16.114
OLT_PROTOCOLO=snmp
OLT_SNMP_COMMUNITY=sua_community
MODO_SIMULACAO=false
```

3. Reinicie o servidor

### Protocolos Suportados

- **SNMP** (padrão) - Porta 161
- **Telnet** - Porta 23
- **SSH** - Porta 22
- **REST API** - Porta 80/443

### Fabricantes Suportados

- Huawei
- ZTE
- Fiberhome
- Genérico (qualquer OLT)

Consulte `INTEGRACAO_OLT.md` para detalhes completos de configuração.

## Notas

O sistema possui modo simulação para testes (quando `MODO_SIMULACAO=true`) e modo real para produção (quando conectado à OLT).


