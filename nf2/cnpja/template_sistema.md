# Template Básico - Sistema CNPJá

Este é um template inicial para começar seu projeto de integração com a API CNPJá.

## Python - template_basico.py

```python
#!/usr/bin/env python3
"""
Sistema de Consulta CNPJá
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
        
        # Endereço
        endereco = dados.get('address', {})
        if endereco:
            print(f"\nEndereço:")
            print(f"  {endereco.get('street', '')}, {endereco.get('number', '')}")
            print(f"  {endereco.get('district', '')} - {endereco.get('city', '')}/{endereco.get('state', '')}")
            print(f"  CEP: {endereco.get('zip', '')}")
        
        # Contatos
        phones = dados.get('phones', [])
        if phones:
            print(f"\nTelefones:")
            for phone in phones[:3]:  # Mostra até 3 telefones
                print(f"  {phone.get('area', '')}{phone.get('number', '')}")
        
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
            elif opcao == '3':
                dados = client.consultar(cnpj, incluir_suframa=True)
            else:  # opcao == '4'
                dados = client.consultar(cnpj, incluir_sintegra=True, incluir_suframa=True)
            
            if dados:
                client.exibir_dados_principais(dados)
                
                # Opção de salvar JSON completo
                salvar = input("Deseja salvar os dados completos em JSON? (s/n): ").lower()
                if salvar == 's':
                    filename = f"cnpj_{client.limpar_cnpj(cnpj)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(dados, f, ensure_ascii=False, indent=2)
                    print(f"Dados salvos em: {filename}")
            else:
                print("Não foi possível obter os dados.")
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
```

## Como usar este template:

1. **Salve o código** em um arquivo Python (ex: `consulta_cnpj.py`)

2. **Execute o sistema**:
   ```bash
   python consulta_cnpj.py
   ```

3. **Funcionalidades incluídas**:
   - Menu interativo
   - Consultas básicas e completas
   - Log de todas as consultas
   - Salvamento dos dados em JSON
   - Tratamento de erros
   - Formatação de CNPJ automática

## Próximas melhorias sugeridas:

1. **Consulta em lote**: Ler CNPJs de um arquivo CSV
2. **Exportação**: Gerar relatórios em PDF ou Excel
3. **Banco de dados**: Armazenar consultas em SQLite
4. **Interface gráfica**: Criar uma GUI com Tkinter ou PyQt
5. **API própria**: Criar um servidor Flask/FastAPI
6. **Agendamento**: Consultas automáticas periódicas
7. **Notificações**: Alertas quando houver mudanças
8. **Dashboard**: Visualização de dados com gráficos

## Estrutura sugerida para projeto completo:

```
projeto_cnpja/
├── README.md
├── requirements.txt
├── config/
│   └── chave_api.txt
├── src/
│   ├── __init__.py
│   ├── client.py
│   ├── models.py
│   └── utils.py
├── tests/
│   └── test_client.py
├── logs/
│   └── consultas_log.txt
└── data/
    └── consultas/
```

## requirements.txt básico:

```
requests==2.31.0
python-dotenv==1.0.0
pandas==2.0.3
openpyxl==3.1.2
```
