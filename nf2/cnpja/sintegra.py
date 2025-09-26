#!/usr/bin/env python3
"""
Sistema de Consulta CNPJá - Versão Corrigida
Autor: [Seu Nome]
Data: 11/08/2025
"""

import requests
import json
import time
from datetime import datetime

# Configurações
API_KEY_FILE = 'chave_api.txt'
BASE_URL = 'https://api.cnpja.com'
LOG_FILE = 'consultas_log.txt'

class CNPJaClient:
    def __init__(self):
        self.api_key = self._carregar_api_key()
        self.headers = {
            'Authorization': self.api_key,
            'Content-Type': 'application/json'
        }
        
    def _carregar_api_key(self):
        """Carrega a chave API do arquivo"""
        try:
            with open(API_KEY_FILE, 'r') as f:
                return f.read().strip()
        except FileNotFoundError:
            print(f"Erro: Arquivo {API_KEY_FILE} não encontrado!")
            exit(1)
    
    def _log_consulta(self, cnpj, status, mensagem=""):
        """Registra a consulta em log"""
        with open(LOG_FILE, 'a') as f:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"{timestamp} | CNPJ: {cnpj} | Status: {status} | {mensagem}\n")
    
    def limpar_cnpj(self, cnpj):
        """Remove formatação do CNPJ"""
        return ''.join(filter(str.isdigit, cnpj))
    
    def consultar(self, cnpj, incluir_sintegra=False, incluir_suframa=False):
        """
        Consulta dados de um CNPJ
        
        Args:
            cnpj: CNPJ a consultar (com ou sem formatação)
            incluir_sintegra: Se True, inclui inscrições estaduais
            incluir_suframa: Se True, inclui dados SUFRAMA
            
        Returns:
            dict com os dados ou None em caso de erro
        """
        cnpj_limpo = self.limpar_cnpj(cnpj)
        
        # Monta os parâmetros
        params = {}
        if incluir_sintegra:
            params['registrations'] = 'BR'
        if incluir_suframa:
            params['suframa'] = 'true'
        
        url = f"{BASE_URL}/office/{cnpj_limpo}"
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                self._log_consulta(cnpj_limpo, "SUCESSO")
                return response.json()
            else:
                self._log_consulta(cnpj_limpo, f"ERRO_{response.status_code}", response.text)
                print(f"Erro {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            self._log_consulta(cnpj_limpo, "ERRO_REDE", str(e))
            print(f"Erro de rede: {e}")
            return None
    
    def exibir_dados_principais(self, dados):
        """Exibe os dados principais de forma formatada"""
        if not dados:
            return
            
        print("\n" + "="*60)
        print("DADOS DA EMPRESA")
        print("="*60)
        
        empresa = dados.get('company', {})
        print(f"Razão Social: {empresa.get('name', 'N/A')}")
        print(f"Nome Fantasia: {dados.get('alias', 'N/A')}")
        print(f"CNPJ: {dados.get('taxId', 'N/A')}")
        print(f"Data de Abertura: {dados.get('founded', 'N/A')}")
        
        # Situação cadastral
        status = dados.get('status', {})
        if status:
            print(f"Situação: {status.get('text', 'N/A')} desde {dados.get('statusDate', 'N/A')}")
        
        # Capital social
        if empresa.get('equity'):
            capital = empresa['equity']
            print(f"Capital Social: R$ {capital:,.2f}")
        
        # Endereço
        endereco = dados.get('address', {})
        if endereco:
            print(f"\nEndereço:")
            print(f"  {endereco.get('street', '')}, {endereco.get('number', '')}")
            if endereco.get('details'):
                print(f"  {endereco.get('details', '')}")
            print(f"  {endereco.get('district', '')} - {endereco.get('city', '')}/{endereco.get('state', '')}")
            print(f"  CEP: {endereco.get('zip', '')}")
        
        # Contatos
        phones = dados.get('phones', [])
        if phones:
            print(f"\nTelefones:")
            for phone in phones[:3]:  # Mostra até 3 telefones
                print(f"  ({phone.get('area', '')}) {phone.get('number', '')}")
        
        # Emails
        emails = dados.get('emails', [])
        if emails:
            print(f"\nEmails:")
            for email in emails[:3]:  # Mostra até 3 emails
                print(f"  {email.get('address', '')}")
        
        # Atividade principal
        main_activity = dados.get('mainActivity', {})
        if main_activity:
            print(f"\nAtividade Principal:")
            print(f"  {main_activity.get('text', '')} (Código: {main_activity.get('id', '')})")
        
        # Atividades secundárias
        side_activities = dados.get('sideActivities', [])
        if side_activities:
            print(f"\nAtividades Secundárias:")
            for activity in side_activities[:3]:
                print(f"  - {activity.get('text', '')} (Código: {activity.get('id', '')})")
        
        # INSCRIÇÕES ESTADUAIS (SINTEGRA)
        registrations = dados.get('registrations', [])
        if registrations:
            print(f"\n{'='*60}")
            print("INSCRIÇÕES ESTADUAIS (SINTEGRA)")
            print("="*60)
            for reg in registrations:
                print(f"\nEstado: {reg.get('state', 'N/A')}")
                print(f"  Número IE: {reg.get('number', 'N/A')}")
                status_ie = reg.get('status', {})
                print(f"  Situação: {status_ie.get('text', 'N/A')}")
                if reg.get('statusDate'):
                    print(f"  Data da Situação: {reg.get('statusDate', '')}")
                print("-"*40)
        elif 'registrations' in str(dados):
            print(f"\n** Nenhuma inscrição estadual encontrada **")
        
        # SUFRAMA
        suframa = dados.get('suframa', [])
        if suframa:
            print(f"\n{'='*60}")
            print("DADOS SUFRAMA")
            print("="*60)
            for suf in suframa:
                print(f"\nNúmero: {suf.get('number', 'N/A')}")
                print(f"Desde: {suf.get('since', 'N/A')}")
                print(f"Aprovado: {'Sim' if suf.get('approved') else 'Não'}")
                status_suf = suf.get('status', {})
                print(f"Situação: {status_suf.get('text', 'N/A')}")
        
        # Sócios
        members = empresa.get('members', [])
        if members:
            print(f"\n{'='*60}")
            print("QUADRO SOCIETÁRIO")
            print("="*60)
            for member in members:
                person = member.get('person', {})
                role = member.get('role', {})
                print(f"\nNome: {person.get('name', 'N/A')}")
                print(f"  Cargo: {role.get('text', 'N/A')}")
                print(f"  Desde: {member.get('since', 'N/A')}")
        
        print("="*60 + "\n")


def menu_principal():
    """Menu interativo principal"""
    client = CNPJaClient()
    
    while True:
        print("\n" + "="*40)
        print("SISTEMA DE CONSULTA CNPJá")
        print("="*40)
        print("1. Consulta básica")
        print("2. Consulta com Inscrições Estaduais")
        print("3. Consulta com SUFRAMA")
        print("4. Consulta completa")
        print("0. Sair")
        print("-"*40)
        
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == '0':
            print("Encerrando sistema...")
            break
        elif opcao in ['1', '2', '3', '4']:
            cnpj = input("Digite o CNPJ: ").strip()
            
            if not cnpj:
                print("CNPJ inválido!")
                continue
            
            print("\nConsultando, aguarde...")
            
            if opcao == '1':
                dados = client.consultar(cnpj)
            elif opcao == '2':
                dados = client.consultar(cnpj, incluir_sintegra=True)
                print("\n[INFO] Consulta incluindo Inscrições Estaduais solicitada")
            elif opcao == '3':
                dados = client.consultar(cnpj, incluir_suframa=True)
                print("\n[INFO] Consulta incluindo SUFRAMA solicitada")
            else:  # opcao == '4'
                dados = client.consultar(cnpj, incluir_sintegra=True, incluir_suframa=True)
                print("\n[INFO] Consulta completa solicitada")
            
            if dados:
                client.exibir_dados_principais(dados)
                
                # Mostra se há dados adicionais disponíveis
                if 'registrations' not in dados and opcao == '1':
                    print("\n💡 Dica: Use a opção 2 para ver Inscrições Estaduais")
                
                # Opção de salvar JSON completo
                salvar = input("\nDeseja salvar os dados completos em JSON? (s/n): ").lower()
                if salvar == 's':
                    tipo_consulta = {
                        '1': 'basica',
                        '2': 'com_ie',
                        '3': 'com_suframa',
                        '4': 'completa'
                    }
                    filename = f"cnpj_{client.limpar_cnpj(cnpj)}_{tipo_consulta[opcao]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(dados, f, ensure_ascii=False, indent=2)
                    print(f"✅ Dados salvos em: {filename}")
            else:
                print("❌ Não foi possível obter os dados.")
        else:
            print("Opção inválida!")
        
        input("\nPressione ENTER para continuar...")


if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\nSistema encerrado pelo usuário.")
    except Exception as e:
        print(f"\nErro inesperado: {e}")
