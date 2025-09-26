# Documentação da API CNPJá

## Visão Geral
A CNPJá oferece uma API REST para consulta de dados empresariais brasileiros, incluindo informações da Receita Federal, Simples Nacional, SINTEGRA e SUFRAMA.

## URLs Base
- **API Comercial (requer autenticação)**: `https://api.cnpja.com/`
- **API Pública Gratuita**: Endpoint específico sem necessidade de autenticação

## Autenticação
A API comercial requer autenticação via chave de API (API Key) que deve ser incluída no header de todas as requisições:

```
Authorization: [sua-chave-de-api]
```

## Endpoints Principais

### 1. Consulta de Estabelecimento (Office)
**Endpoint**: `GET /office/{cnpj}`

Fornece informações cadastrais do estabelecimento, incluindo:
- Situação da inscrição
- Endereço completo
- Contatos (telefone, email)
- Atividades econômicas (CNAEs)
- Quadro societário
- Data de abertura
- Capital social

**Exemplo de Requisição**:
```bash
curl \
  --request GET \
  --url 'https://api.cnpja.com/office/04337168000148' \
  --header 'Authorization: [sua-chave-de-api]'
```

### 2. Consulta de Inscrições Estaduais
**Endpoint**: `GET /office/{cnpj}?registrations={UF}`

Parâmetros:
- `registrations`: Use `BR` para todas as UFs ou especifique UFs separadas por vírgula (ex: `PR,RS,SC`)

**Exemplo**:
```bash
curl \
  --request GET \
  --url 'https://api.cnpja.com/office/04337168000148?registrations=BR' \
  --header 'Authorization: [sua-chave-de-api]'
```

### 3. Consulta SUFRAMA
**Endpoint**: `GET /office/{cnpj}?suframa=true`

**Exemplo**:
```bash
curl \
  --request GET \
  --url 'https://api.cnpja.com/office/04337168000148?suframa=true' \
  --header 'Authorization: [sua-chave-de-api]'
```

## Parâmetros de Cache

### Estratégias de Cache
- `CACHE_IF_FRESH`: Retorna do cache se os dados forem mais recentes que maxAge
- `CACHE_IF_ERROR`: Tenta consulta online primeiro, usa cache se houver erro

### Parâmetros:
- `maxAge`: Idade máxima dos dados em dias (ex: `maxAge=7`)
- `maxStale`: Usado com CACHE_IF_ERROR, define idade máxima do cache em caso de erro

**Exemplo**:
```
maxAge=7&maxStale=30
```
Retorna dados do cache se mais recentes que 7 dias, caso contrário tenta consulta online. Se houver falha, retorna do cache se mais recente que 30 dias.

## Formato de Resposta

As respostas são retornadas em formato JSON. Exemplo de estrutura:

```json
{
  "updated": "2021-07-17T14:46:27Z",
  "taxId": "04337168000148",
  "alias": "MOTO HONDA",
  "founded": "1975-07-05",
  "head": true,
  "company": {
    "id": 4337168,
    "name": "MOTO HONDA DA AMAZONIA LTDA",
    "equity": 1466281857,
    // ... demais campos
  },
  "registrations": [
    // Lista de inscrições estaduais
  ],
  "suframa": [
    {
      "number": "200106023",
      "since": "2018-03-20",
      "approved": true,
      "status": {
        "id": 1,
        "text": "Ativa"
      }
      // ... demais campos
    }
  ]
}
```

## Limites de Uso

### Taxa por Minuto
- Define a quantidade máxima de consultas por minuto
- Varia conforme o plano contratado

### Créditos
- Consumidos ao realizar consultas online
- Consultas ao cache não consomem créditos

## Códigos de Erro

### Autenticação
- `401`: Chave de API inválida ou ausente

### Limites
- Erro quando há insuficiência de créditos
- Erro quando excede o limite de requisições por minuto

## Observações Importantes

1. **CNPJ Formato**: Use apenas números, sem formatação (ex: `04337168000148`)

2. **Dados Atualizados**: A API oferece acesso a informações atualizadas com atraso máximo de 45 dias para estabelecimentos ativos

3. **Fontes de Dados**:
   - Receita Federal: Dados cadastrais, situação, contatos, endereço, CNAEs e sócios
   - Simples Nacional: Indicador de opção e datas de inclusão
   - SINTEGRA: Inscrições estaduais e situação cadastral

4. **API Gratuita**: Existe uma versão gratuita da API sem necessidade de autenticação, mas com funcionalidades limitadas

## Exemplo de Integração Básica

```javascript
// Exemplo em JavaScript/Node.js
const axios = require('axios');

const API_KEY = 'd8f6a093-6089-4ea0-95df-5345399737ca-f351910d-941a-43da-9bfe-a473766dcf1d';
const CNPJ = '14674829000184';

async function consultarCNPJ(cnpj) {
  try {
    const response = await axios.get(
      `https://api.cnpja.com/office/${cnpj}`,
      {
        headers: {
          'Authorization': API_KEY
        }
      }
    );
    
    console.log('Dados da empresa:', response.data);
    return response.data;
  } catch (error) {
    console.error('Erro na consulta:', error.response?.data || error.message);
  }
}

// Uso
consultarCNPJ(CNPJ);
```

## Suporte e Recursos Adicionais

- **Documentação Completa**: https://cnpja.com/api
- **Referência da API**: https://cnpja.com/api/reference
- **Especificação OpenAPI**: Disponível para integração automatizada

## Notas sobre Cobertura Estadual

Para consultas SINTEGRA, alguns estados podem não estar disponíveis. Verifique a documentação atualizada para a lista completa de estados cobertos.
