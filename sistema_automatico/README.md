# Sistema Automático de Emissão de NFe - v2.0

Sistema profissional que monitora uma pasta e processa automaticamente arquivos de texto para gerar NFe, baseado em modelos XML validados em produção.

## 🚀 Características

- ✅ **Modelos XML Validados**: Usa estrutura XML exata que funcionou em produção
- ✅ **Parser Inteligente**: Aceita múltiplos formatos de entrada (chave:valor, JSON, XML)
- ✅ **Gerador XML Completo**: Gera todos os grupos obrigatórios da NFe 4.00
- ✅ **Ambiente de Produção**: Configurado para emissão real no SEFAZ
- ✅ **Tratamento de Erros**: Move arquivos com erro para pasta específica
- ✅ **Logs Detalhados**: Registra todas as operações para auditoria

## 📁 Estrutura de Pastas

```
sistema_automatico/
├── input/          # Coloque aqui os arquivos .txt com dados da NFe
├── output/         # XMLs assinados, protocolados e respostas do SEFAZ  
├── processed/      # Arquivos de entrada já processados com sucesso
├── errors/         # Arquivos que geraram erro no processamento
├── logs/           # Logs detalhados do sistema
├── certificado.pfx # Certificado digital A1 (copiar da pasta principal)
├── XMLGenerator.php    # Gerador de XML baseado em modelos de produção
├── TextParser.php      # Parser inteligente de arquivos texto
└── nfe_watcher.php     # Sistema principal de monitoramento
```

## 🔧 Instalação

1. **Certificado Digital**: 
   ```bash
   # Copie o certificado para esta pasta
   cp ../MP_COMERCIO_DE_TINTAS_EPOXI*.pfx certificado.pfx
   ```

2. **Dependências PHP**:
   ```bash
   composer install
   ```

## 🎯 Como Usar

1. **Iniciar o Sistema**:
   ```bash
   php nfe_watcher.php
   ```

2. **Adicionar Notas para Processar**:
   - Crie um arquivo .txt com os dados da NFe
   - Coloque o arquivo na pasta `input/`
   - O sistema processará automaticamente em 2 segundos

3. **Verificar Resultados**:
   - XMLs assinados e protocolados em `output/`
   - Arquivos processados em `processed/`
   - Logs detalhados em `logs/`

## 📝 Formato do Arquivo de Entrada

### Formato Chave:Valor (Recomendado)

```text
# DADOS DA NOTA
numero_nfe: 5001
serie: 1
natureza_operacao: Venda de mercadoria

# DADOS DO CLIENTE
cliente_nome: DMB CONSTRUTORA LTDA EPP
cliente_cnpj: 13537193000166
cliente_ie: 509008870117
cliente_endereco: RUA RIO DE JANEIRO
cliente_numero: 870
cliente_complemento: FUNDOS
cliente_bairro: CENTRO
cliente_cidade: PARAPUA
cliente_codigo_cidade: 3536208
cliente_uf: SP
cliente_cep: 17730-000
cliente_telefone: 11 97383-680
cliente_email: comercial@dmbconstrutora.com.br

# PRODUTOS (podem ter múltiplos)
produto_codigo: RAL7035-15L
produto_descricao: TINTA EPOXI DUPLA FUNCAO 15L CINZA CLARO
produto_ncm: 32089010
produto_cfop: 5118
produto_unidade: UN
produto_quantidade: 10
produto_valor_unitario: 1071.43

produto_codigo: CAT-3L
produto_descricao: CATALISADOR 3 LTS
produto_quantidade: 14
produto_valor_unitario: 357.14

# TRANSPORTE
modalidade_frete: CIF
transportadora_nome: TRANSLIGUE TRANSP SERVICOS LTDA
transportadora_cnpj: 03629957000602

# PAGAMENTO
forma_pagamento: boleto
prazo_pagamento: 30 dias

# INFORMAÇÕES ADICIONAIS
observacoes: ENTREGA EM 5 DIAS ÚTEIS
```

### Campos Aceitos

#### Identificação da Nota
- `numero_nfe`, `numero`, `nf`: Número da nota
- `serie`: Série (padrão: 1)
- `natureza_operacao`, `natureza`: Natureza da operação

#### Cliente/Destinatário
- `cliente_nome`, `destinatario_nome`: Nome/Razão Social
- `cliente_cnpj`, `cnpj`: CNPJ (14 dígitos)
- `cliente_cpf`, `cpf`: CPF (11 dígitos)
- `cliente_ie`, `ie`: Inscrição Estadual
- `cliente_endereco`, `logradouro`: Endereço
- `cliente_numero`: Número
- `cliente_complemento`: Complemento
- `cliente_bairro`: Bairro
- `cliente_cidade`, `municipio`: Cidade
- `cliente_codigo_cidade`: Código IBGE do município
- `cliente_uf`, `estado`: UF (sigla do estado)
- `cliente_cep`: CEP
- `cliente_telefone`, `fone`: Telefone
- `cliente_email`: E-mail

#### Produtos
- `produto_codigo`: Código do produto
- `produto_descricao`: Descrição
- `produto_ncm`: NCM (8 dígitos)
- `produto_cfop`: CFOP
- `produto_unidade`: Unidade (UN, CX, KG, etc)
- `produto_quantidade`: Quantidade
- `produto_valor_unitario`: Valor unitário
- `produto_valor_total`: Valor total

#### Transporte
- `modalidade_frete`: CIF, FOB, etc
- `transportadora_nome`: Nome da transportadora
- `transportadora_cnpj`: CNPJ da transportadora

#### Pagamento
- `forma_pagamento`: dinheiro, boleto, cartao_credito, pix, etc
- `prazo_pagamento`: vista, 30 dias, etc

#### Informações Adicionais
- `observacoes`, `info_adicional`: Texto livre

## 🔍 Exemplo Completo

Veja o arquivo `exemplo_formato.txt` para um exemplo completo e funcional.

## ⚙️ Configurações

### Ambiente
- **Produção**: `tpAmb = 1` (padrão)
- **Homologação**: `tpAmb = 2` (para testes)

Edite em `nfe_watcher.php` linha 37.

### Certificado Digital
- Formato: A1 (.pfx)
- Senha: Configurada em `$certificatePassword`
- Validade: Verificar antes de emitir

## 📊 Códigos de Retorno SEFAZ

- **100**: Autorizado o uso da NF-e
- **101**: Cancelamento de NF-e homologado
- **102**: Inutilização de número homologado
- **103**: Lote recebido com sucesso
- **104**: Lote processado
- **105**: Lote em processamento
- **106**: Lote não localizado
- **107**: Serviço em operação
- **108**: Serviço paralisado

## 🛠️ Troubleshooting

### Erro de Certificado
- Verificar se o arquivo `certificado.pfx` existe
- Confirmar a senha em `$certificatePassword`
- Verificar validade do certificado

### XML Rejeitado
- Verificar logs em `logs/nfe_YYYY-MM-DD.log`
- Conferir código de erro retornado pelo SEFAZ
- Validar dados do cliente (CNPJ, IE, endereço)

### Arquivo não Processado
- Verificar formato do arquivo (deve ser .txt)
- Confirmar que está na pasta `input/`
- Verificar permissões de leitura/escrita

## 📚 Documentação Adicional

- [Manual NFe 4.00](http://www.nfe.fazenda.gov.br/portal/principal.aspx)
- [Tabela de CST](http://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=Iy/5Qol1YbE=)
- [Códigos CFOP](http://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=E984ZUIP648=)
- [Tabela NCM](http://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=/rYO91n8pYg=)

## 🔒 Segurança

- **NUNCA** commitar o certificado digital no git
- **SEMPRE** manter backups do certificado em local seguro
- **PROTEGER** a senha do certificado
- **VALIDAR** todos os dados antes de enviar ao SEFAZ

## 📈 Melhorias Futuras

- [ ] Interface web para visualização de status
- [ ] Geração automática de DANFE (PDF)
- [ ] Envio de e-mail com NFe autorizada
- [ ] API REST para integração com outros sistemas
- [ ] Dashboard com estatísticas de emissão

## 📞 Suporte

Em caso de dúvidas sobre o sistema, consulte os logs detalhados em `logs/` ou verifique os XMLs de exemplo em `../notas_modelo/`.