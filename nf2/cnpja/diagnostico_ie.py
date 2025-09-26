#!/usr/bin/env python3
"""
Script de Diagnóstico - API CNPJá
Verifica se as inscrições estaduais estão sendo retornadas
"""

import requests
import json

# Configurações
API_KEY_FILE = 'chave_api.txt'
BASE_URL = 'https://api.cnpja.com'

def carregar_api_key():
    try:
        with open(API_KEY_FILE, 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"Erro: Arquivo {API_KEY_FILE} não encontrado!")
        exit(1)

def testar_inscricoes_estaduais(cnpj):
    """Testa se a API está retornando inscrições estaduais"""
    api_key = carregar_api_key()
    headers = {'Authorization': api_key}
    
    cnpj_limpo = ''.join(filter(str.isdigit, cnpj))
    
    print(f"\n🔍 Testando CNPJ: {cnpj_limpo}")
    print("="*50)
    
    # Teste 1: Consulta básica
    print("\n1️⃣ CONSULTA BÁSICA (sem parâmetros)")
    url1 = f"{BASE_URL}/office/{cnpj_limpo}"
    try:
        resp1 = requests.get(url1, headers=headers)
        if resp1.status_code == 200:
            dados1 = resp1.json()
            print("✅ Status: SUCESSO")
            print(f"   Campos retornados: {list(dados1.keys())}")
            print(f"   Tem 'registrations'? {'SIM' if 'registrations' in dados1 else 'NÃO'}")
        else:
            print(f"❌ Erro: {resp1.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # Teste 2: Consulta com inscrições estaduais
    print("\n2️⃣ CONSULTA COM INSCRIÇÕES ESTADUAIS (registrations=BR)")
    url2 = f"{BASE_URL}/office/{cnpj_limpo}?registrations=BR"
    try:
        resp2 = requests.get(url2, headers=headers)
        if resp2.status_code == 200:
            dados2 = resp2.json()
            print("✅ Status: SUCESSO")
            print(f"   Campos retornados: {list(dados2.keys())}")
            print(f"   Tem 'registrations'? {'SIM' if 'registrations' in dados2 else 'NÃO'}")
            
            if 'registrations' in dados2:
                regs = dados2['registrations']
                if regs:
                    print(f"\n   📋 Inscrições Estaduais encontradas: {len(regs)}")
                    for reg in regs:
                        print(f"      • {reg.get('state', '??')}: {reg.get('number', 'N/A')} - {reg.get('status', {}).get('text', 'N/A')}")
                else:
                    print("   ⚠️  Campo 'registrations' existe mas está vazio")
            
            # Salvar resultado para análise
            with open(f'diagnostico_{cnpj_limpo}.json', 'w', encoding='utf-8') as f:
                json.dump(dados2, f, ensure_ascii=False, indent=2)
            print(f"\n💾 Dados completos salvos em: diagnostico_{cnpj_limpo}.json")
        else:
            print(f"❌ Erro: {resp2.status_code}")
            print(f"   Resposta: {resp2.text}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # Teste 3: Verificar diferença entre as consultas
    print("\n3️⃣ COMPARAÇÃO ENTRE CONSULTAS")
    try:
        if 'dados1' in locals() and 'dados2' in locals():
            campos_extras = set(dados2.keys()) - set(dados1.keys())
            if campos_extras:
                print(f"✅ Campos adicionais na consulta com IE: {campos_extras}")
            else:
                print("⚠️  Nenhum campo adicional encontrado")
    except:
        print("❌ Não foi possível comparar as consultas")

# Testar com o CNPJ fornecido
if __name__ == "__main__":
    print("DIAGNÓSTICO - API CNPJá")
    print("="*50)
    
    cnpj_teste = input("Digite o CNPJ para teste (ou ENTER para usar 14674829000184): ").strip()
    if not cnpj_teste:
        cnpj_teste = "14674829000184"
    
    testar_inscricoes_estaduais(cnpj_teste)
    
    print("\n" + "="*50)
    print("📌 POSSÍVEIS CAUSAS SE NÃO RETORNAR IE:")
    print("1. A empresa não possui inscrição estadual ativa")
    print("2. A empresa é prestadora de serviços (não contribuinte ICMS)")
    print("3. Dados ainda não disponíveis na API")
    print("4. Limitação do plano/créditos")
    print("\n💡 Tente consultar uma empresa de comércio/indústria conhecida")
    print("   como exemplo para verificar se a API está funcionando")
