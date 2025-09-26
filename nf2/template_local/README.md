# Template de Agente MCP (Model Context Protocol)

## 📋 Visão Geral

Este é um **sistema template** para criação de agentes MCP - assistentes de IA conectados a servidores específicos via protocolo MCP. O sistema foi projetado para ser facilmente duplicável e adaptável para diferentes tipos de servidores (arquivos locais, APIs bancárias, serviços web, etc.).

### Características Principais

- ✅ **100% Configurável via Arquivos Externos** - Sem necessidade de editar código
- ✅ **Arquitetura Genérica** - Funciona com qualquer servidor MCP
- ✅ **Sistema de Sessões Isoladas** - Cada conversa tem seu próprio contexto
- ✅ **Logs Detalhados** - Rastreamento completo de todas as operações
- ✅ **Suporte a Aliases** - Comandos personalizáveis para cada domínio

## 🏗️ Estrutura do Sistema

```
template_local/
├── config/                      # Configurações externas
│   ├── config.json             # Configurações do sistema
│   └── tools.json              # Ferramentas disponíveis
│
├── agente_mcp/                 # Núcleo do agente (código fixo)
│   ├── chat_claude.py          # Interface principal com Claude
│   ├── cliente_simples.py     # Cliente MCP genérico
│   ├── config_loader.py       # Carregador de configurações
│   ├── gerenciador_sessoes.py # Gerenciamento de sessões
│   ├── logger_sistema.py      # Sistema de logging
│   └── instrucao_cliente.txt  # Instruções para a IA
│
├── servidor_mcp/               # Servidor MCP (variável por agente)
│   ├── src/                    # Código fonte TypeScript
│   ├── dist/                   # Código compilado JavaScript
│   └── package.json           # Configurações Node.js
│
└── api_claude.txt             # Chave API da Anthropic
```

## Arquitetura do Sistema

### Componentes Principais

#### 1. **Agente MCP** (`agente_mcp/`)
Interface Python que gerencia a comunicação entre usuário, Claude AI e servidor MCP.

##### Módulos Principais:

- **`chat_claude.py`** (641 linhas)
  - Chat interativo com Claude Sonnet 4
  - Sistema de marcadores XML para comandos (`<usuario>`, `<mcp>`, `<contexto-mcp>`)
  - Loop de processamento com até 10 iterações e timeout de 5 minutos
  - Integração com API Anthropic para processamento de linguagem natural
  - Sistema de contexto persistente por sessão

- **`cliente_simples.py`** (213 linhas)
  - Cliente MCP minimalista usando subprocessos
  - Comunicação JSON-RPC com servidor Node.js
  - Interface simplificada para comandos: ler, escrever, listar, deletar, procurar
  - Conversão automática de caminhos relativos para absolutos

- **`gerenciador_sessoes.py`** (87 linhas)
  - Sistema de sessões com códigos únicos formato telefone brasileiro
  - Estrutura isolada de arquivos por sessão
  - Integração com sistema de logging

- **`logger_sistema.py`** (263 linhas)
  - Logging detalhado de todas interações
  - Rastreamento de tempo de execução
  - Categorização de logs: USUARIO, IA, MCP, SERVIDOR, ERRO
  - Wrapper para cliente MCP com logging automático

#### 2. **Servidor MCP** (`servidor_mcp/`)
Servidor TypeScript/Node.js implementando o protocolo MCP.

##### Arquivo Principal:

- **`src/index.ts`** (389 linhas)
  - Servidor MCP implementando protocolo de contexto de modelo
  - Operações de sistema de arquivos seguras com sandboxing
  - Ferramentas disponíveis:
    - `read_file`: Leitura de arquivos
    - `write_file`: Escrita de arquivos
    - `list_files`: Listagem de diretórios
    - `delete_file`: Deleção de arquivos/diretórios
    - `create_directory`: Criação de diretórios
    - `file_info`: Informações de arquivos
    - `search_files`: Busca por padrão/conteúdo
  - Comunicação via STDIO com protocolo JSON-RPC

## Fluxo de Funcionamento

### 1. Inicialização
```
Usuário → chat_claude.py → GerenciadorSessoes → Nova sessão criada
                         → ClienteMCP → Servidor MCP iniciado
```

### 2. Processamento de Mensagem
```
1. Usuário envia mensagem
2. Sistema adiciona instruções e histórico
3. Envia para Claude AI
4. Claude responde com marcadores XML
5. Sistema extrai e processa marcadores:
   - <usuario>: Exibe para usuário
   - <mcp>: Executa comando via servidor
   - <contexto-mcp>: Adiciona ao contexto da sessão
6. Loop até não haver mais comandos MCP
```

### 3. Execução de Comandos MCP
```
Cliente Python → JSON-RPC → Servidor Node.js → Sistema de Arquivos
                         ← Resposta        ← Resultado
```

## Sistema de Marcadores

### Marcadores Disponíveis:

1. **`<usuario>...</usuario>`**
   - Mensagens para exibir ao usuário
   - Salvas no histórico da conversa

2. **`<mcp>...</mcp>`**
   - Comandos para o servidor MCP
   - Processados sequencialmente
   - Resultados retornados para a IA

3. **`<contexto-mcp>...</contexto-mcp>`**
   - Anotações de raciocínio da IA
   - Mantidas durante a sessão
   - Auxilia continuidade entre comandos

## Comandos MCP Suportados

```
ler <arquivo>              - Lê conteúdo de arquivo
escrever <arquivo> <texto> - Escreve/sobrescreve arquivo
listar [pasta]            - Lista arquivos e diretórios
deletar <arquivo>         - Remove arquivo ou pasta vazia
procurar <padrão> [texto] - Busca arquivos por nome/conteúdo
```

## Sistema de Sessões

- **Código único**: Formato telefone brasileiro (ex: 11987654321)
- **Isolamento**: Cada sessão possui:
  - Arquivo de histórico JSON próprio
  - Arquivo de contexto temporário
  - Log detalhado independente
- **Persistência**: Histórico mantido entre execuções

## Sistema de Logging

### Níveis de Log:
- `[USUARIO→SISTEMA]`: Entrada do usuário
- `[SISTEMA→IA]`: Prompts para Claude
- `[IA→SISTEMA]`: Respostas da IA
- `[MCP→SERVIDOR]`: Comandos MCP
- `[SERVIDOR→MCP]`: Respostas do servidor
- `[ERRO-*]`: Diferentes tipos de erro

### Métricas Rastreadas:
- Tempo de resposta da API
- Tempo de execução de comandos
- Número de iterações
- Tamanho de mensagens

## Configuração e Dependências

### Python (Agente MCP):
- `requests`: Comunicação com API Anthropic
- Python 3.x padrão (json, subprocess, threading, pathlib)

### Node.js (Servidor MCP):
- `@modelcontextprotocol/sdk`: SDK oficial MCP
- TypeScript 5.x
- Node.js 22.x (via nvm)

### Arquivos de Configuração:
- `api_claude.txt`: Chave da API Anthropic
- `instrucao_cliente.txt`: Instruções para a IA
- `package.json`: Dependências Node.js
- `tsconfig.json`: Configuração TypeScript

## Segurança

### Medidas Implementadas:
1. **Sandboxing de Arquivos**: Servidor restringe acesso ao diretório base
2. **Validação de Caminhos**: Prevenção de path traversal
3. **Timeout de Operações**: Configurável via config.json
4. **Limite de Iterações**: Configurável via config.json
5. **Logging Completo**: Auditoria de todas operações

## Estrutura de Diretórios

```
template_local/
├── agente_mcp/
│   ├── chat_claude.py         # Interface principal
│   ├── cliente_simples.py     # Cliente MCP
│   ├── gerenciador_sessoes.py # Gerenciamento de sessões
│   ├── logger_sistema.py      # Sistema de logging
│   ├── instrucao_cliente.txt  # Instruções para IA
│   ├── historico.json         # Histórico global
│   ├── logs/                  # Logs detalhados
│   └── sessoes/               # Dados por sessão
├── servidor_mcp/
│   ├── src/
│   │   └── index.ts          # Servidor MCP
│   ├── dist/                 # JavaScript compilado
│   ├── package.json          # Configuração npm
│   └── tsconfig.json         # Configuração TypeScript
└── api_claude.txt            # Chave API (não versionada)
```

## Uso do Sistema

### Execução:
```bash
# Terminal principal
cd agente_mcp/
python3 chat_claude.py

# O servidor MCP é iniciado automaticamente
```

### Exemplo de Interação:
```
Você: leia o arquivo config.json e me diga o que contém
Claude: [processa com marcadores MCP]
Claude: O arquivo config.json contém as configurações...
```

## Características Técnicas Notáveis

1. **Processamento Multi-comando**: Suporte para múltiplos comandos MCP em sequência
2. **Contexto Persistente**: Manutenção de contexto durante toda a sessão
3. **Recuperação de Erros**: Sistema continua funcionando após erros em comandos
4. **Rastreabilidade Completa**: Todos os passos são logados com timestamp
5. **Isolamento de Sessões**: Múltiplas conversas simultâneas sem interferência

## Observações de Implementação

- O sistema usa modelo Claude Sonnet 4 (`claude-sonnet-4-20250514`)
- Comunicação servidor-cliente via STDIO/JSON-RPC
- Node.js executado via caminho absoluto do nvm
- Histórico mantido em formato JSON estruturado
- Suporte a comandos com espaços sem necessidade de aspas