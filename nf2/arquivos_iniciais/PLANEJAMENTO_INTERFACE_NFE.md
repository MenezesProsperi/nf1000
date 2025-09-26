# PLANEJAMENTO DETALHADO - INTERFACE NFE
## Backend PHP + Frontend Streamlit

### ARQUITETURA PROPOSTA

```
Sistema NFe Interface
├── backend/ (PHP)
│   ├── api/
│   │   ├── emitir_nfe.php          # Endpoint principal - emite NFe completa
│   │   ├── consultar_status.php    # Consulta status SEFAZ
│   │   ├── gerar_pdf.php          # Gera PDF da NFe
│   │   ├── listar_nfes.php        # Lista NFes emitidas
│   │   ├── produtos.php           # CRUD produtos
│   │   ├── clientes.php           # CRUD clientes
│   │   └── config.php             # Configurações API
│   ├── classes/
│   │   ├── NFeAPI.php             # Classe principal API
│   │   └── Database.php           # Conexão banco (SQLite simples)
│   └── storage/
│       ├── nfes/                  # XMLs gerados
│       ├── pdfs/                  # PDFs gerados
│       └── database.sqlite        # BD simples
│
├── frontend/ (Python/Streamlit)
│   ├── app.py                     # Aplicação principal
│   ├── pages/
│   │   ├── 1_emitir_nfe.py       # Página emissão
│   │   ├── 2_consultar_nfe.py    # Página consultas
│   │   ├── 3_produtos.py         # Gestão produtos
│   │   └── 4_clientes.py         # Gestão clientes
│   ├── components/
│   │   ├── api_client.py         # Cliente API
│   │   └── utils.py              # Utilitários
│   └── requirements.txt          # Dependências Python
│
└── [arquivos existentes mantidos]
    ├── dados_nfe.php
    ├── emissor_simplificado.php
    ├── emitir_nfe_PRODUCAO.php
    └── gerar_pdf_correto.php
```

### FASE 1: BACKEND API PHP

#### 1.1 Estrutura Base
- Criar diretório `backend/`
- Configurar headers CORS
- Sistema de resposta JSON padronizado
- Tratamento de erros centralizado

#### 1.2 Endpoints Principais

**POST /api/emitir_nfe.php**
```json
{
  "cliente": {
    "razao_social": "Nome Cliente",
    "cnpj": "00.000.000/0001-00",
    "endereco": {...}
  },
  "produtos": [
    {
      "codigo": "PROD001",
      "descricao": "Produto 1",
      "quantidade": 2,
      "valor_unitario": 100.00
    }
  ]
}
```

**GET /api/listar_nfes.php**
```json
{
  "nfes": [
    {
      "numero": 4001,
      "chave": "35250914674829...",
      "cliente": "Cliente Nome",
      "valor": 4232.00,
      "data": "2025-09-24",
      "status": "autorizada"
    }
  ]
}
```

**GET /api/consultar_status.php?chave=35250914...**
**GET /api/gerar_pdf.php?numero=4001**
**GET /api/produtos.php** (CRUD)
**GET /api/clientes.php** (CRUD)

#### 1.3 Integração Sistema Atual
- Adaptar `dados_nfe.php` para receber dados dinâmicos
- Usar `emissor_simplificado.php` como base
- Chamar `emitir_nfe_PRODUCAO.php` internamente
- Usar `gerar_pdf_correto.php` para PDFs

### FASE 2: FRONTEND STREAMLIT

#### 2.1 Aplicação Principal (app.py)
```python
import streamlit as st

st.set_page_config(
    page_title="Sistema NFe",
    page_icon="🧾",
    layout="wide"
)

st.title("🧾 Sistema de Emissão de NFe")
st.sidebar.success("Selecione uma página acima")
```

#### 2.2 Página Emissão NFe (1_emitir_nfe.py)
- Formulário cliente (razão social, CNPJ, endereço)
- Tabela produtos (editável com st.data_editor)
- Botões: "Emitir NFe", "Gerar PDF"
- Progress bar durante processamento
- Download automático PDF
- Exibição chave/protocolo

#### 2.3 Página Consultas (2_consultar_nfe.py)
- Lista NFes emitidas
- Filtros: data, cliente, status
- Botões: "Consultar Status", "Download PDF", "Download XML"
- Métricas: total NFes, valor total

#### 2.4 Gestão Produtos/Clientes
- CRUD simples com st.data_editor
- Formulários de cadastro
- Importação CSV

#### 2.5 Cliente API (api_client.py)
```python
import requests
import streamlit as st

class NFEClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def emitir_nfe(self, dados):
        response = requests.post(f"{self.base_url}/api/emitir_nfe.php",
                               json=dados)
        return response.json()
```

### FASE 3: BANCO DE DADOS SIMPLES

#### 3.1 SQLite Schema
```sql
CREATE TABLE nfes (
    id INTEGER PRIMARY KEY,
    numero INTEGER UNIQUE,
    chave VARCHAR(44),
    cliente_razao VARCHAR(255),
    cliente_cnpj VARCHAR(18),
    valor_total DECIMAL(10,2),
    data_emissao DATE,
    status VARCHAR(50),
    xml_path VARCHAR(255),
    pdf_path VARCHAR(255)
);

CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    codigo VARCHAR(50),
    descricao VARCHAR(255),
    ncm VARCHAR(8),
    valor_unitario DECIMAL(10,2)
);

CREATE TABLE clientes (
    id INTEGER PRIMARY KEY,
    razao_social VARCHAR(255),
    cnpj VARCHAR(18),
    endereco_logradouro VARCHAR(255),
    endereco_numero VARCHAR(10),
    endereco_bairro VARCHAR(100),
    endereco_cidade VARCHAR(100),
    endereco_uf VARCHAR(2),
    endereco_cep VARCHAR(9)
);
```

### FASE 4: EXECUÇÃO E DEPLOYMENT

#### 4.1 Backend PHP
```bash
# Servidor embutido PHP para desenvolvimento
cd backend && php -S localhost:8000
```

#### 4.2 Frontend Streamlit
```bash
# Instalar dependências
pip install streamlit requests pandas
# Executar aplicação
streamlit run frontend/app.py
```

### CRONOGRAMA ESTIMADO

**Dia 1: Backend API (4-6 horas)**
- Estrutura base e endpoints principais
- Integração com sistema atual
- Testes básicos

**Dia 2: Frontend Streamlit (4-6 horas)**
- Interface emissão NFe
- Cliente API e integração
- Interface consultas

**Dia 3: Refinamentos (2-4 horas)**
- Gestão produtos/clientes
- Melhorias UX
- Testes integrados

### RECURSOS NECESSÁRIOS

**PHP:**
- Sistema atual (já funcionando)
- Servidor web (Apache/Nginx ou php -S)
- SQLite (já incluído no PHP)

**Python:**
- streamlit
- requests
- pandas
- sqlite3 (built-in)

### VANTAGENS DESTA ARQUITETURA

✅ **Zero reescrita** - mantém sistema NFe funcional
✅ **Interface moderna** - Streamlit é intuitivo
✅ **API REST** - pode ser usada por outros clientes
✅ **Banco simples** - SQLite sem configuração
✅ **Desenvolvimento rápido** - 2-3 dias total
✅ **Manutenção fácil** - tecnologias conhecidas
✅ **Escalável** - pode migrar BD depois

### RISCOS E MITIGAÇÕES

**Risco:** CORS entre localhost:8000 e localhost:8501
**Mitigação:** Headers CORS no PHP

**Risco:** Certificado digital em API
**Mitigação:** Validar paths e permissões

**Risco:** Timeout em requisições longas
**Mitigação:** Aumentar timeouts, progress bars

### PRÓXIMOS PASSOS

1. Aprovar planejamento
2. Criar estrutura de diretórios
3. Implementar API PHP básica
4. Implementar interface Streamlit
5. Testes e refinamentos