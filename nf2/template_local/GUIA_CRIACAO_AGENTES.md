# 🚀 Guia Completo: Como Criar Novos Agentes MCP

## 📖 Índice

1. [Conceitos Fundamentais](#conceitos-fundamentais)
2. [Passo a Passo Detalhado](#passo-a-passo-detalhado)
3. [Exemplos Práticos](#exemplos-práticos)
4. [Troubleshooting](#troubleshooting)
5. [Referência Rápida](#referência-rápida)

---

## 🎯 Conceitos Fundamentais

### O que é um Agente MCP?

Um **Agente MCP** é um sistema que conecta:
- **Claude AI** (processamento de linguagem natural)
- **Servidor MCP** (executa ações específicas)
- **Interface Python** (gerencia a comunicação)

### Arquitetura Modular

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Usuário   │────▶│  Agente MCP  │────▶│ Servidor    │
│             │◀────│   (Python)   │◀────│    MCP      │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │  Claude API  │
                    └──────────────┘
```

### O que é Fixo vs Variável

**FIXO (não muda):**
- `chat_claude.py` - Interface com Claude
- `cliente_simples.py` - Cliente genérico MCP
- `config_loader.py` - Carregador de configurações
- `gerenciador_sessoes.py` - Sistema de sessões
- `logger_sistema.py` - Sistema de logs

**VARIÁVEL (muda por agente):**
- `servidor_mcp/` - Servidor específico do domínio
- `config/config.json` - Configurações
- `config/tools.json` - Ferramentas disponíveis
- `instrucao_cliente.txt` - Instruções para IA

---

## 📝 Passo a Passo Detalhado

### Passo 1: Duplicar o Template

```bash
# Copiar template
cp -r template_local/ agente_bancario/

# Entrar na pasta
cd agente_bancario/
```

### Passo 2: Configurar API Key

```bash
# Criar arquivo com sua chave API
echo "sk-ant-api03-..." > api_claude.txt
```

### Passo 3: Atualizar Configurações Básicas

Edite `config/config.json`:

```json
{
  "sistema": {
    "diretorio_base": "/caminho/completo/agente_bancario",
    "node_path": "/usr/bin/node",
    "modelo_ia": "claude-sonnet-4-20250514",
    "api_version": "2023-06-01",
    "timeout_segundos": 300,
    "max_iteracoes": 30,
    "converter_caminhos": false  // ← IMPORTANTE para APIs
  },
  "servidor": {
    "nome": "Servidor Bancário ABC",
    "descricao": "Interface com sistema bancário",
    "caminho_relativo": "servidor_mcp/dist/index.js"
  }
}
```

**Notas Importantes:**
- `converter_caminhos`: 
  - `true` = Para servidores que trabalham com arquivos locais
  - `false` = Para APIs, bancos de dados, serviços web

### Passo 4: Definir Ferramentas Disponíveis

Edite `config/tools.json`:

```json
{
  "tools": {
    "get_balance": {
      "aliases": ["saldo", "consultar_saldo", "ver_saldo"],
      "descricao": "Consulta saldo da conta"
    },
    "list_transactions": {
      "aliases": ["transacoes", "extrato", "movimentacao"],
      "descricao": "Lista últimas transações"
    },
    "transfer_money": {
      "aliases": ["transferir", "pix", "ted", "enviar"],
      "descricao": "Transfere dinheiro entre contas"
    },
    "pay_bill": {
      "aliases": ["pagar", "boleto", "conta"],
      "descricao": "Paga boletos e contas"
    }
  }
}
```

### Passo 5: Implementar/Substituir Servidor MCP

#### Opção A: Usar Servidor Existente

```bash
# Remover servidor de exemplo
rm -rf servidor_mcp/

# Copiar seu servidor
cp -r /caminho/seu_servidor_bancario/ servidor_mcp/

# Instalar dependências
cd servidor_mcp/
npm install
npm run build
```

#### Opção B: Criar Servidor do Zero

Estrutura mínima em `servidor_mcp/src/index.ts`:

```typescript
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

const server = new Server({
  name: 'servidor-bancario',
  version: '1.0.0',
}, {
  capabilities: {
    tools: {}
  }
});

// Registrar ferramentas
server.setRequestHandler('tools/list', async () => ({
  tools: [
    {
      name: 'get_balance',
      description: 'Consulta saldo da conta',
      inputSchema: {
        type: 'object',
        properties: {
          account: { type: 'string' }
        }
      }
    },
    // ... outras ferramentas
  ]
}));

// Implementar ferramentas
server.setRequestHandler('tools/call', async (request) => {
  const { name, arguments: args } = request.params;
  
  switch(name) {
    case 'get_balance':
      // Sua lógica aqui
      return {
        content: [{
          type: 'text',
          text: `Saldo: R$ 1.234,56`
        }]
      };
    // ... outros casos
  }
});

// Iniciar servidor
const transport = new StdioServerTransport();
await server.connect(transport);
```

### Passo 6: Ajustar Instruções para IA

Edite `agente_mcp/instrucao_cliente.txt`:

```text
INSTRUÇÕES PARA O ASSISTENTE BANCÁRIO

1. IDENTIDADE E PROPÓSITO
Você é um assistente bancário capaz de:
- Consultar saldos e extratos
- Realizar transferências
- Pagar contas e boletos
- Fornecer informações sobre transações

2. COMANDOS DISPONÍVEIS

Comandos que você pode usar com <mcp>:

get_balance <conta>
  Exemplo: get_balance 12345-6
  Função: Retorna o saldo da conta

list_transactions <conta> [dias]
  Exemplo: list_transactions 12345-6 30
  Função: Lista transações dos últimos N dias

transfer_money <origem> <destino> <valor>
  Exemplo: transfer_money 12345-6 67890-1 100.00
  Função: Transfere valor entre contas

[... resto das instruções ...]
```

### Passo 7: Testar o Agente

```bash
# Voltar para pasta do agente
cd agente_mcp/

# Executar
python3 chat_claude.py
```

---

## 💡 Exemplos Práticos

### Exemplo 1: Agente de E-mail

**tools.json:**
```json
{
  "tools": {
    "list_emails": {
      "aliases": ["emails", "caixa_entrada", "inbox"],
      "descricao": "Lista e-mails recentes"
    },
    "send_email": {
      "aliases": ["enviar", "mandar_email"],
      "descricao": "Envia e-mail"
    },
    "search_emails": {
      "aliases": ["buscar_email", "procurar"],
      "descricao": "Busca e-mails por termo"
    }
  }
}
```

### Exemplo 2: Agente de Clima

**tools.json:**
```json
{
  "tools": {
    "get_weather": {
      "aliases": ["clima", "tempo", "previsao"],
      "descricao": "Consulta clima de uma cidade"
    },
    "get_forecast": {
      "aliases": ["previsao_semana", "proximos_dias"],
      "descricao": "Previsão para próximos dias"
    }
  }
}
```

### Exemplo 3: Agente de Database

**tools.json:**
```json
{
  "tools": {
    "query": {
      "aliases": ["consulta", "select", "buscar"],
      "descricao": "Executa consulta SQL"
    },
    "insert": {
      "aliases": ["inserir", "adicionar", "criar"],
      "descricao": "Insere dados na tabela"
    },
    "update": {
      "aliases": ["atualizar", "modificar", "alterar"],
      "descricao": "Atualiza registros"
    }
  }
}
```

---

## 🔧 Troubleshooting

### Problema: "Comando não reconhecido"

**Causa:** Ferramenta não está em `tools.json`

**Solução:** Adicionar ferramenta e seus aliases:
```json
"nova_ferramenta": {
  "aliases": ["alias1", "alias2"],
  "descricao": "Descrição"
}
```

### Problema: "Erro ao executar comando"

**Causa:** Servidor MCP não implementa a ferramenta

**Solução:** Verificar se o servidor tem a ferramenta implementada:
```typescript
case 'nova_ferramenta':
  // Implementação aqui
  break;
```

### Problema: Conversão de caminhos indesejada

**Causa:** `converter_caminhos: true` para API

**Solução:** Em `config.json`:
```json
"converter_caminhos": false
```

### Problema: Servidor não inicia

**Causa:** Caminho do Node.js incorreto

**Solução:** Descobrir caminho correto:
```bash
which node
# Atualizar em config.json
```

---

## 📋 Referência Rápida

### Checklist para Novo Agente

- [ ] Copiar pasta template
- [ ] Configurar API key
- [ ] Atualizar `config.json`
  - [ ] diretorio_base
  - [ ] node_path
  - [ ] converter_caminhos
  - [ ] nome do servidor
- [ ] Definir ferramentas em `tools.json`
- [ ] Implementar/copiar servidor MCP
- [ ] Compilar servidor (`npm run build`)
- [ ] Ajustar instruções da IA
- [ ] Testar funcionamento

### Estrutura de Comando MCP

```python
# No chat_claude.py, comandos são processados assim:
"comando arg1 arg2 arg3"
↓
tool_name = primeira_palavra (ou alias)
argumentos = resto_da_linha
↓
cliente.executar_tool(tool_name, **argumentos)
```

### Fluxo de Dados

```
1. Usuário: "consulte meu saldo"
2. IA: <mcp>get_balance 12345</mcp>
3. Python: cliente.executar_tool("get_balance", account="12345")
4. Servidor: Processa e retorna saldo
5. IA: <usuario>Seu saldo é R$ 1.234,56</usuario>
6. Usuário vê: "Seu saldo é R$ 1.234,56"
```

### Arquivos que NUNCA Mudam

```
agente_mcp/
├── chat_claude.py         ✗ Não modificar
├── cliente_simples.py     ✗ Não modificar
├── config_loader.py       ✗ Não modificar
├── gerenciador_sessoes.py ✗ Não modificar
└── logger_sistema.py      ✗ Não modificar
```

### Arquivos que SEMPRE Mudam

```
config/
├── config.json            ✓ Sempre atualizar
└── tools.json             ✓ Sempre personalizar

servidor_mcp/              ✓ Substituir completamente
instrucao_cliente.txt      ✓ Adaptar ao domínio
```

---

## 🎓 Dicas Avançadas

### 1. Ferramentas com Parâmetros Complexos

Para ferramentas que precisam de múltiplos parâmetros:

```json
"criar_reuniao": {
  "aliases": ["agendar", "marcar"],
  "descricao": "Agenda reunião",
  "parametros": {
    "titulo": "string",
    "data": "string",
    "participantes": "array"
  }
}
```

### 2. Debugging

Ativar logs detalhados:
- Verificar `logs/` para logs por sessão
- Verificar `painel_IA.txt` para interações com API
- Usar `print()` no servidor MCP para debug

### 3. Performance

- Limite iterações para APIs lentas
- Use timeout maior para operações complexas
- Configure em `config.json`:
```json
"timeout_segundos": 600,  // 10 minutos
"max_iteracoes": 50       // Mais tentativas
```

### 4. Múltiplos Servidores

Para agente que conecta múltiplos serviços:
1. Criar servidor "proxy" que chama outros serviços
2. Ou criar ferramentas que chamam diferentes APIs
3. Manter interface unificada em `tools.json`

---

## 📚 Recursos Adicionais

- **Documentação MCP**: [modelcontextprotocol.io](https://modelcontextprotocol.io)
- **Claude API**: [docs.anthropic.com](https://docs.anthropic.com)
- **Exemplos de Servidores**: GitHub do MCP

---

**Última atualização**: Dezembro 2024
**Versão do Template**: 1.0.0