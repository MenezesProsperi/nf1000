# Exemplos Práticos - API CNPJá

## Índice
1. [Configuração Inicial](#configuração-inicial)
2. [Exemplos com cURL](#exemplos-com-curl)
3. [Exemplos em Python](#exemplos-em-python)
4. [Exemplos em JavaScript](#exemplos-em-javascript)
5. [Tratamento de Erros](#tratamento-de-erros)

## Configuração Inicial

Antes de começar, certifique-se de ter:
- Sua chave de API (armazenada no arquivo chave_api.txt)
- Um ambiente de desenvolvimento configurado
- Uma ferramenta para fazer requisições HTTP (cURL, Postman, ou uma linguagem de programação)

## Exemplos com cURL

### 1. Consulta Básica de CNPJ
```bash
curl -X GET \
  https://api.cnpja.com/office/06990590000123 \
  -H 'Authorization: SUA_CHAVE_API_AQUI'
```

### 2. Consulta com Inscrições Estaduais de Todos os Estados
```bash
curl -X GET \
  'https://api.cnpja.com/office/06990590000123?registrations=BR' \
  -H 'Authorization: SUA_CHAVE_API_AQUI'
```

### 3. Consulta com Inscrições Estaduais Específicas
```bash
curl -X GET \
  'https://api.cnpja.com/office/06990590000123?registrations=SP,RJ,MG' \
  -H 'Authorization: SUA_CHAVE_API_AQUI'
```

### 4. Consulta com Dados SUFRAMA
```bash
curl -X GET \
  'https://api.cnpja.com/office/06990590000123?suframa=true' \
  -H 'Authorization: SUA_CHAVE_API_AQUI'
```

### 5. Consulta com Cache (dados até 7 dias)
```bash
curl -X GET \
  'https://api.cnpja.com/office/06990590000123?maxAge=7' \
  -H 'Authorization: SUA_CHAVE_API_AQUI'
```

## Exemplos em Python

### 1. Configuração Básica
```python
import requests
import json

# Carregar chave API do arquivo
with open('chave_api.txt', 'r') as f:
    API_KEY = f.read().strip()

BASE_URL = 'https://api.cnpja.com'
HEADERS = {
    'Authorization': API_KEY,
    'Content-Type': 'application/json'
}
```

### 2. Função para Consultar CNPJ
```python
def consultar_cnpj(cnpj, opcoes=None):
    """
    Consulta dados de um CNPJ
    
    Args:
        cnpj (str): CNPJ a ser consultado (apenas números)
        opcoes (dict): Opções adicionais como registrations, suframa, etc.
    
    Returns:
        dict: Dados da empresa ou None em caso de erro
    """
    url = f"{BASE_URL}/office/{cnpj}"
    
    # Adicionar parâmetros opcionais
    params = {}
    if opcoes:
        params.update(opcoes)
    
    try:
        response = requests.get(url, headers=HEADERS, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na consulta: {e}")
        return None
```

### 3. Exemplos de Uso
```python
# Consulta básica
dados = consultar_cnpj('06990590000123')
if dados:
    print(f"Razão Social: {dados['company']['name']}")
    print(f"Nome Fantasia: {dados.get('alias', 'N/A')}")
    print(f"Situação: {dados.get('status', {}).get('text', 'N/A')}")

# Consulta com inscrições estaduais
dados_com_ie = consultar_cnpj('06990590000123', {'registrations': 'BR'})
if dados_com_ie and 'registrations' in dados_com_ie:
    for ie in dados_com_ie['registrations']:
        print(f"IE {ie['state']}: {ie['number']} - {ie['status']['text']}")

# Consulta com SUFRAMA
dados_suframa = consultar_cnpj('06990590000123', {'suframa': 'true'})
```

### 4. Consulta em Lote
```python
def consultar_cnpjs_lote(lista_cnpjs):
    """
    Consulta múltiplos CNPJs
    
    Args:
        lista_cnpjs (list): Lista de CNPJs para consultar
    
    Returns:
        dict: Dicionário com CNPJ como chave e dados como valor
    """
    resultados = {}
    
    for cnpj in lista_cnpjs:
        print(f"Consultando CNPJ: {cnpj}")
        dados = consultar_cnpj(cnpj)
        if dados:
            resultados[cnpj] = dados
        # Pequena pausa para não exceder limites de taxa
        time.sleep(0.5)
    
    return resultados

# Uso
cnpjs = ['06990590000123', '11222333000181', '44555666000197']
resultados = consultar_cnpjs_lote(cnpjs)
```

## Exemplos em JavaScript

### 1. Configuração com Node.js
```javascript
const axios = require('axios');
const fs = require('fs');

// Carregar chave API
const API_KEY = fs.readFileSync('chave_api.txt', 'utf8').trim();
const BASE_URL = 'https://api.cnpja.com';

// Configurar axios
const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Authorization': API_KEY
  }
});
```

### 2. Função Assíncrona para Consultar
```javascript
async function consultarCNPJ(cnpj, opcoes = {}) {
  try {
    const params = new URLSearchParams(opcoes);
    const response = await api.get(`/office/${cnpj}?${params}`);
    return response.data;
  } catch (error) {
    if (error.response) {
      console.error('Erro da API:', error.response.data);
    } else {
      console.error('Erro de rede:', error.message);
    }
    return null;
  }
}
```

### 3. Exemplos de Uso com async/await
```javascript
async function exemplosDeUso() {
  // Consulta básica
  const dados = await consultarCNPJ('06990590000123');
  if (dados) {
    console.log('Empresa:', dados.company.name);
    console.log('Situação:', dados.status?.text);
  }
  
  // Consulta com inscrições estaduais
  const dadosComIE = await consultarCNPJ('06990590000123', {
    registrations: 'SP,RJ'
  });
  
  // Consulta com cache
  const dadosCache = await consultarCNPJ('06990590000123', {
    maxAge: 7,
    maxStale: 30
  });
}

// Executar exemplos
exemplosDeUso();
```

### 4. Integração com Express.js
```javascript
const express = require('express');
const app = express();

app.get('/api/cnpj/:cnpj', async (req, res) => {
  const { cnpj } = req.params;
  const opcoes = req.query; // registrations, suframa, etc.
  
  try {
    const dados = await consultarCNPJ(cnpj, opcoes);
    if (dados) {
      res.json(dados);
    } else {
      res.status(404).json({ erro: 'CNPJ não encontrado' });
    }
  } catch (error) {
    res.status(500).json({ erro: 'Erro interno do servidor' });
  }
});

app.listen(3000, () => {
  console.log('Servidor rodando na porta 3000');
});
```

## Tratamento de Erros

### Códigos de Status HTTP Comuns
- **200**: Sucesso
- **401**: Não autorizado (chave API inválida)
- **403**: Proibido (sem créditos ou limite excedido)
- **404**: CNPJ não encontrado
- **429**: Muitas requisições (limite de taxa excedido)
- **500**: Erro interno do servidor

### Exemplo de Tratamento Robusto (Python)
```python
import time
from requests.exceptions import RequestException

def consultar_com_retry(cnpj, max_tentativas=3):
    """
    Consulta CNPJ com retry automático
    """
    for tentativa in range(max_tentativas):
        try:
            response = requests.get(
                f"{BASE_URL}/office/{cnpj}",
                headers=HEADERS,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                # Limite de taxa excedido, aguardar
                print(f"Limite excedido. Aguardando...")
                time.sleep(60)  # Aguardar 1 minuto
            elif response.status_code == 401:
                print("Erro de autenticação. Verifique sua chave API.")
                return None
            else:
                print(f"Erro {response.status_code}: {response.text}")
                
        except RequestException as e:
            print(f"Erro de rede na tentativa {tentativa + 1}: {e}")
            if tentativa < max_tentativas - 1:
                time.sleep(5)  # Aguardar antes de tentar novamente
    
    return None
```

## Dicas e Boas Práticas

1. **Gerenciamento de Taxa**: Implemente delays entre requisições para evitar exceder limites
2. **Cache Local**: Armazene resultados localmente para evitar consultas desnecessárias
3. **Validação de CNPJ**: Valide o formato do CNPJ antes de fazer a requisição
4. **Logs**: Mantenha logs de todas as consultas para auditoria
5. **Segurança**: Nunca exponha sua chave API em código público

## Função Utilitária para Validar CNPJ
```python
def validar_cnpj(cnpj):
    """
    Valida se um CNPJ está no formato correto
    """
    # Remove caracteres não numéricos
    cnpj = ''.join(filter(str.isdigit, cnpj))
    
    # Verifica se tem 14 dígitos
    if len(cnpj) != 14:
        return False
    
    # Verifica se não é uma sequência de números iguais
    if cnpj == cnpj[0] * 14:
        return False
    
    # Aqui você pode adicionar a validação completa do dígito verificador
    # Por simplicidade, retornamos True se passou nas validações básicas
    return True

# Uso
cnpj = "06.990.590/0001-23"
if validar_cnpj(cnpj):
    cnpj_limpo = ''.join(filter(str.isdigit, cnpj))
    dados = consultar_cnpj(cnpj_limpo)
```
