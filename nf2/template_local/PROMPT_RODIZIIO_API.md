# Documento de Compreensão - Sistema de Rodízio de Chaves API

## Contexto do Projeto
Sistema de chat com Claude usando API da Anthropic, funcionando perfeitamente em produção.

## Situação Atual Identificada
1. **Arquivo de chaves**: `api_claude.txt` contém 6 chaves API
2. **Uso atual**: Sistema carrega apenas primeira chave (linha 1) no início da execução
3. **Local de uso**: Chave usada em `chat_claude.py` linha 40 (headers HTTP)
4. **Funcionamento**: Uma única chave para todas as requisições da sessão

## Requisito do Usuário
- Implementar rodízio automático entre as 6 chaves disponíveis
- A cada nova chamada de API, usar uma chave diferente
- Sistema deve continuar funcionando sem riscos
- Não pode danificar o funcionamento atual

## Solução Proposta (Para Aprovação)

### Arquitetura de Rodízio
1. **Gerenciador de Chaves Centralizado**
   - Novo módulo isolado: `gerenciador_api_keys.py`
   - Carrega todas as 6 chaves na inicialização
   - Mantém índice da próxima chave a usar
   - Rotaciona circularmente (1→2→3→4→5→6→1...)

2. **Integração Mínima**
   - Modificar apenas 2 pontos em `chat_claude.py`:
     - Inicialização: usar gerenciador ao invés de ler arquivo direto
     - Headers: obter chave do gerenciador antes de cada requisição

3. **Tratamento de Falhas**
   - Se uma chave falhar (rate limit), tentar próxima automaticamente
   - Registrar em log qual chave foi usada em cada requisição
   - Fallback para comportamento original se necessário

### Implementação Técnica

```python
# gerenciador_api_keys.py
class GerenciadorAPIKeys:
    def __init__(self, arquivo_chaves):
        # Carrega todas as chaves do arquivo
        # Inicializa índice em 0

    def obter_proxima_chave(self):
        # Retorna chave atual
        # Incrementa índice (circular)
        # Registra uso em log

    def marcar_chave_com_erro(self, chave):
        # Marca temporariamente como indisponível
        # Pula para próxima
```

### Modificações em chat_claude.py

**Antes (linha 27-33):**
```python
api_file = os.path.join(self.base_dir, 'api_claude.txt')
with open(api_file, 'r') as f:
    self.api_key = f.read().strip()
```

**Depois:**
```python
from gerenciador_api_keys import GerenciadorAPIKeys
self.gerenciador_keys = GerenciadorAPIKeys(api_file)
```

**Antes (linha 40):**
```python
self.headers = {
    "x-api-key": self.api_key,
    ...
}
```

**Depois (em cada requisição):**
```python
headers = {
    "x-api-key": self.gerenciador_keys.obter_proxima_chave(),
    ...
}
```

## Benefícios
1. **Distribuição de carga**: Uso equilibrado das 6 chaves
2. **Maior throughput**: Evita limites de taxa por chave
3. **Resiliência**: Se uma chave falhar, outras continuam
4. **Transparência**: Sistema continua funcionando identicamente
5. **Rastreabilidade**: Logs mostram qual chave foi usada

## Riscos Mitigados
1. **Rollback fácil**: Basta reverter 2 arquivos
2. **Isolamento**: Lógica nova em módulo separado
3. **Compatibilidade**: Não altera fluxo de dados existente
4. **Testes**: Pode ser testado isoladamente

