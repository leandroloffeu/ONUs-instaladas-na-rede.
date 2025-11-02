"""
Script para testar conexão com a OLT
Use este script para diagnosticar problemas de conexão
"""
from config import OLT_CONFIG, SISTEMA_CONFIG
from olt_integration import criar_conector

def testar_conexao():
    print("="*60)
    print("TESTE DE CONEXÃO COM OLT")
    print("="*60)
    print(f"\nHost: {OLT_CONFIG['host']}")
    print(f"Porta: {OLT_CONFIG['port']}")
    print(f"Protocolo: {OLT_CONFIG['protocolo'].upper()}")
    print(f"Modo Simulação: {SISTEMA_CONFIG['modo_simulacao']}")
    print("\n" + "-"*60)
    
    if SISTEMA_CONFIG['modo_simulacao']:
        print("⚠️  Modo simulação está ativo!")
        print("   Para testar OLT real, defina MODO_SIMULACAO=false")
        return
    
    try:
        print("🔌 Criando conector...")
        connector = criar_conector(OLT_CONFIG)
        
        if not connector:
            print("❌ Não foi possível criar o conector")
            return
        
        print("🔗 Tentando conectar...")
        if connector.conectar():
            print("✅ Conexão estabelecida com sucesso!")
            
            print("\n📡 Obtendo lista de ONUs...")
            onus = connector.obter_onus()
            
            if onus:
                print(f"✅ {len(onus)} ONUs encontradas!")
                print("\nPrimeiras ONUs:")
                for i, onu in enumerate(onus[:5], 1):
                    print(f"  {i}. {onu}")
                if len(onus) > 5:
                    print(f"  ... e mais {len(onus) - 5} ONUs")
            else:
                print("⚠️  Nenhuma ONU retornada")
                print("   Isso pode ser normal se:")
                print("   - A OLT não tem OIDs/parsers implementados ainda")
                print("   - É necessário ajustar configurações")
                print("   - A OLT não retornou dados no formato esperado")
            
            print("\n🔌 Desconectando...")
            connector.desconectar()
            print("✅ Desconexão concluída")
            
        else:
            print("❌ Falha ao conectar com a OLT")
            print("\nPossíveis causas:")
            print("  - IP ou porta incorretos")
            print("  - Credenciais inválidas")
            print("  - Firewall bloqueando conexão")
            print("  - OLT não está acessível")
            print("\nSugestões:")
            print("  1. Verifique se consegue pingar o IP:", OLT_CONFIG['host'])
            print("  2. Teste o protocolo manualmente (SNMP, Telnet, SSH)")
            print("  3. Verifique as credenciais no arquivo .env ou config.py")
            
    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)

if __name__ == '__main__':
    testar_conexao()

