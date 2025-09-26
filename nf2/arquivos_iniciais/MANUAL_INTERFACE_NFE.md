# 🧾 MANUAL DA INTERFACE NFE
## Backend PHP + Frontend Streamlit

### 📋 ÍNDICE
1. [Instalação e Configuração](#instalação-e-configuração)
2. [Como Usar](#como-usar)
3. [Funcionalidades](#funcionalidades)
4. [Resolução de Problemas](#resolução-de-problemas)
5. [Manutenção](#manutenção)

---

## 🚀 INSTALAÇÃO E CONFIGURAÇÃO

### PRÉ-REQUISITOS
- **PHP 7.4+** com OpenSSL 3.0
- **Python 3.8+**
- **Certificado Digital** MP_COMERCIO_AES.pfx
- **Sistema NFePHP** funcionando (já configurado)

### PASSO 1: INSTALAR DEPENDÊNCIAS PYTHON
```bash
cd frontend
pip install -r requirements.txt
```

### PASSO 2: INICIAR BACKEND PHP
```bash
cd backend
php -S localhost:8000
```

### PASSO 3: INICIAR FRONTEND STREAMLIT
```bash
cd frontend
streamlit run app.py
```

### PASSO 4: ACESSAR SISTEMA
- **Frontend:** http://localhost:8501
- **Backend API:** http://localhost:8000/backend/api/

---

## 🎯 COMO USAR

### 📝 EMITIR NFE

1. **Acesse:** http://localhost:8501
2. **Navegue:** "📝 Emitir NFe"
3. **Preencha:**
   - Dados do cliente (razão social, CNPJ, endereço)
   - Produtos (código, descrição, quantidade, valor)
4. **Clique:** "🚀 Emitir NFe"
5. **Aguarde:** Processamento (30-60 segundos)
6. **Receba:** Número, chave, protocolo
7. **Download:** PDF e XML automaticamente

### 📊 CONSULTAR NFES

1. **Navegue:** "📊 Consultar NFes"
2. **Visualize:** Lista de NFes emitidas
3. **Filtre:** Por quantidade (10, 25, 50, 100)
4. **Ações:**
   - 📄 Download PDF
   - 📋 Download XML
   - 🔍 Ver detalhes completos

### ⚙️ CONFIGURAÇÕES

1. **Navegue:** "⚙️ Configurações"
2. **Verifique:**
   - 🏢 Dados da empresa
   - 📦 Produtos (em desenvolvimento)
   - 👥 Clientes (em desenvolvimento)
   - 🔧 Status do sistema

---

## 🎛️ FUNCIONALIDADES

### ✅ IMPLEMENTADAS

**Backend PHP:**
- ✅ API REST completa
- ✅ Integração NFePHP
- ✅ Banco SQLite automático
- ✅ Geração XML/PDF
- ✅ Envio SEFAZ síncrono
- ✅ Downloads de arquivos

**Frontend Streamlit:**
- ✅ Interface moderna e responsiva
- ✅ Formulário completo de emissão
- ✅ Lista e consulta de NFes
- ✅ Métricas e gráficos
- ✅ Validações de dados
- ✅ Status em tempo real

### 🚧 EM DESENVOLVIMENTO
- CRUD Produtos
- CRUD Clientes
- Relatórios avançados
- Backup automático
- Logs de auditoria

---

## 📡 ENDPOINTS DA API

### POST /backend/api/emitir_nfe.php
**Emite uma NFe**
```json
{
  "cliente": {
    "razao_social": "Nome Cliente",
    "cnpj": "12345678000100",
    "endereco": {
      "logradouro": "Rua Exemplo",
      "numero": "123",
      "bairro": "Centro",
      "municipio": "São Paulo",
      "uf": "SP",
      "cep": "01234567",
      "codigomunicipio": "3550308"
    }
  },
  "produtos": [
    {
      "codigo": "PROD01",
      "descricao": "Produto Exemplo",
      "ncm": "32089010",
      "unidade": "UN",
      "quantidade": 2,
      "valor_unitario": 100.50
    }
  ]
}
```

### GET /backend/api/listar_nfes.php
**Lista NFes emitidas**
```bash
# Parâmetros opcionais:
# ?limit=50 (padrão: 50)
```

### GET /backend/api/consultar_status.php
**Status da SEFAZ**

### GET /backend/api/download.php
**Download de arquivos**
```bash
# Parâmetros obrigatórios:
# ?numero=4001&tipo=pdf
# ?numero=4001&tipo=xml
```

---

## 🔧 RESOLUÇÃO DE PROBLEMAS

### ❌ ERRO: "Backend não está conectado"

**Causa:** Servidor PHP não iniciado
**Solução:**
```bash
cd backend
php -S localhost:8000
```

### ❌ ERRO: "SEFAZ Offline"

**Causa:** Problemas de conectividade ou certificado
**Solução:**
1. Verificar conexão internet
2. Verificar certificado MP_COMERCIO_AES.pfx
3. Testar: http://localhost:8000/backend/api/consultar_status.php

### ❌ ERRO: "Timeout na requisição"

**Causa:** Processamento NFe demora mais que 60s
**Solução:**
- Aguardar conclusão do processamento
- Verificar se NFe foi emitida no backend
- Consultar lista de NFes

### ❌ ERRO: "Module not found"

**Causa:** Dependências Python não instaladas
**Solução:**
```bash
cd frontend
pip install -r requirements.txt
```

### ❌ ERRO: "Permission denied" nos arquivos

**Causa:** Permissões de escrita
**Solução:**
```bash
chmod -R 755 backend/storage/
```

---

## 🗄️ ESTRUTURA DE ARQUIVOS

```
projeto/
├── backend/                    # Backend PHP
│   ├── api/                   # Endpoints da API
│   │   ├── emitir_nfe.php
│   │   ├── listar_nfes.php
│   │   ├── consultar_status.php
│   │   └── download.php
│   ├── classes/               # Classes PHP
│   │   ├── Database.php
│   │   └── NFeAPI.php
│   └── storage/              # Armazenamento
│       ├── database.sqlite   # Banco SQLite
│       ├── nfes/            # XMLs gerados
│       └── pdfs/            # PDFs gerados
│
├── frontend/                 # Frontend Streamlit
│   ├── app.py               # Aplicação principal
│   ├── components/          # Componentes
│   │   └── api_client.py
│   └── pages/              # Páginas
│       ├── 1_📝_Emitir_NFe.py
│       ├── 2_📊_Consultar_NFes.py
│       └── 3_⚙️_Configurações.py
│
└── [arquivos existentes]    # Sistema NFe atual
    ├── dados_nfe.php       # ✅ Mantido
    ├── emissor_simplificado.php # ✅ Mantido
    ├── emitir_nfe_PRODUCAO.php  # ✅ Mantido
    └── gerar_pdf_correto.php    # ✅ Mantido
```

---

## 🛠️ MANUTENÇÃO

### BACKUP REGULAR
```bash
# Backup banco de dados
cp backend/storage/database.sqlite backup/db_$(date +%Y%m%d).sqlite

# Backup arquivos NFe
tar -czf backup/nfes_$(date +%Y%m%d).tar.gz backend/storage/nfes/ backend/storage/pdfs/
```

### LIMPEZA DE ARQUIVOS ANTIGOS
```bash
# Remover XMLs/PDFs mais de 1 ano
find backend/storage/ -name "*.xml" -mtime +365 -delete
find backend/storage/ -name "*.pdf" -mtime +365 -delete
```

### MONITORAMENTO
- **Logs PHP:** Ver console do `php -S localhost:8000`
- **Logs Streamlit:** Ver console do `streamlit run app.py`
- **Espaço em disco:** Monitorar `backend/storage/`
- **SEFAZ:** Verificar status regularmente

### UPDATES
```bash
# Atualizar dependências Python
pip install --upgrade -r requirements.txt

# Verificar versão NFePHP
composer show | grep nfephp
```

---

## 📊 MÉTRICAS E PERFORMANCE

### CAPACIDADE ATUAL
- **NFes/hora:** ~120 (processamento síncrono)
- **Armazenamento:** Ilimitado (SQLite + arquivos)
- **Usuários simultâneos:** 1-5 (desenvolvimento)

### OTIMIZAÇÕES FUTURAS
- Cache de consultas
- Processamento assíncrono
- Banco PostgreSQL/MySQL
- Load balancing

---

## 🆘 SUPORTE

### CONTATOS
- **Desenvolvedor:** Sistema interno
- **NFePHP:** https://github.com/nfephp-org/sped-nfe
- **Streamlit:** https://docs.streamlit.io

### LOGS IMPORTANTES
- `backend/storage/` - Arquivos gerados
- Console PHP - Erros de backend
- Console Streamlit - Erros de frontend
- Browser DevTools - Erros JavaScript

---

## 🎯 PRÓXIMAS VERSÕES

### v1.1 (Próximo)
- ✅ CRUD Produtos/Clientes
- ✅ Relatórios PDF
- ✅ Backup automático

### v1.2 (Futuro)
- ✅ Multi-empresa
- ✅ API externa
- ✅ Mobile PWA

---

**🎉 SISTEMA PRONTO PARA PRODUÇÃO!**

*Documentação criada em: 24/09/2025*
*Sistema NFe MP Comércio v1.0*