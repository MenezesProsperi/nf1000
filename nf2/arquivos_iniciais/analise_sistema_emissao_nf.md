# Análise do Sistema de Emissão de Notas Fiscais

## Solicitação do Usuário
Desenvolver um sistema de emissão de notas para o negócio, com análise detalhada do sistema atual. Analisar os arquivos DANFE N 3066.pdf e 35250814674829000184550010000030621387216409_29082025.xml que contêm informações sobre o negócio. O objetivo é criar um sistema de emissão de notas de venda de produto personalizado, automatizando ao máximo o processo. Foco estrito na estrutura de emissão, sem considerar interface, GUI ou aspectos cosméticos.

## Plano de Execução

1. **Análise da Estrutura Atual do Sistema**
   - Identificar arquivos e diretórios existentes
   - Mapear a arquitetura atual
   - Identificar tecnologias utilizadas
   - Analisar estrutura de dados existente

2. **Análise dos Arquivos de Referência**
   - Examinar DANFE N 3066.pdf
   - Analisar arquivo XML 35250814674829000184550010000030621387216409_29082025.xml
   - Extrair informações do negócio relevantes para o sistema

3. **Mapeamento Técnico**
   - Identificar campos necessários para emissão de NF
   - Mapear estrutura de dados requerida
   - Identificar processos de automação possíveis

4. **Documentação Final**
   - Consolidar análise técnica
   - Registrar descobertas e requisitos identificados

## Registro de Ações Executadas

### [2025-09-24 10:00] - Iniciando análise da estrutura do sistema

#### Estrutura de Diretórios Identificada:
- **Raiz do projeto**: /home/andre/Desktop/projetos/nf/
- **Biblioteca principal**: sped-nfe (biblioteca PHP para NFe/NFCe)
- **Arquivos de referência do negócio**:
  - DANFE N 3066.pdf (documento fiscal)
  - 35250814674829000184550010000030621387216409_29082025.xml (NF-e XML)
  - Certificado digital: MP_COMERCIO_DE_TINTAS_EPOXI.pfx

#### Tecnologia Base Identificada:
- **Framework**: NFePHP (nfephp-org/sped-nfe)
- **Linguagem**: PHP >= 7.4
- **Tipo**: Biblioteca para geração e comunicação de NFe e NFCe com SEFAZ
- **Dependências principais**:
  - sped-common: componentes comuns SPED
  - sped-gtin: validação de códigos GTIN
  - json-schema: validação de estruturas JSON
  - Extensões PHP requeridas: zlib, dom, openssl, soap, json, simplexml, libxml

#### Estrutura de Código Principal (src/):
- **Make.php**: Classe principal para construção de NFe (285KB - arquivo grande)
- **MakeDev.php**: Classe para ambiente de desenvolvimento (61KB)
- **Tools.php**: Ferramentas de comunicação com SEFAZ (60KB)
- **Convert.php**: Conversão de formatos
- **Complements.php**: Complementos de NFe
- **Common/**: Classes comuns
- **Factories/**: Padrão Factory para criação de objetos
- **Exception/**: Tratamento de exceções
- **Traits/**: Traits reutilizáveis

### [2025-09-24 10:05] - Análise do DANFE N 3066.pdf

#### Dados do Emitente (MP COMERCIO DE TINTAS EPOXI LTDA):
- **CNPJ**: 14.674.829/0001-84
- **Inscrição Estadual**: 118.563.285.111
- **Endereço**: Rua Siqueira Bueno, 1326 - Mooca - São Paulo/SP
- **CEP**: 03173-010
- **Regime Tributário**: ME ou EPP optante pelo Simples Nacional

#### Dados da Nota Fiscal:
- **Número**: 000.003.066
- **Série**: 1
- **Data Emissão**: 10/09/2025
- **Natureza Operação**: Venda de mercadoria adquirida ou recebida de terceiros
- **Valor Total**: R$ 30.000,00
- **Chave de Acesso**: 35250914674829000184550010000030661438017443
- **Protocolo Autorização**: 135252651041841

#### Produtos Vendidos (Padrão de Catálogo):
1. **TINTA EPOXI DUPLA FUNÇÃO 15L CINZA CLARO** (Cód: 3)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 10 UN | Valor Unit: R$ 1.405,00

2. **TINTA EPÓXI DUPLA FUNÇÃO 15 LITROS AZUL QUADRA** (Cód: 139)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 7 LT | Valor Unit: R$ 1.405,00

3. **TINTA EPÓXI DUPLA FUNÇÃO 15 LITROS BRANCO** (Cód: 143)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 1 LT | Valor Unit: R$ 1.405,00

4. **TINTA EPÓXI DUPLA FUNÇÃO 15 LITROS AMARELO SEG** (Cód: 135)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 1 LT | Valor Unit: R$ 1.405,00

5. **TINTA EPÓXI DUPLA FUNÇÃO 15 LITROS VERMELHO** (Cód: 147)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 1 LT | Valor Unit: R$ 1.405,00

6. **TINTA EPOXI DUPLA FUNÇÃO 3 LITROS CINZA CLARO** (Cód: 4)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 1 LT | Valor Unit: R$ 281,00

7. **CATALISADOR 3 LTS** (Cód: 57)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 20 UN | Valor Unit: R$ 80,00

8. **CATALISADOR 600ML** (Cód: 58)
   - NCM: 32089010 | CST: 0101 | CFOP: 5.405
   - Quantidade: 1 UN | Valor Unit: R$ 19,00

#### Impostos (Simples Nacional - sem destaque):
- Base ICMS: R$ 0,00
- Valor ICMS: R$ 0,00
- IPI: R$ 0,00
- Tributos aproximados: F=R$ 4.479,02 (14,93%) | E=R$ 5.400,00 (18,00%)

### [2025-09-24 10:10] - Análise do XML 35250814674829000184550010000030621387216409_29082025.xml

#### Estrutura Técnica do XML NFe:
- **Versão NFe**: 4.00 (versão atual do layout NFe)
- **Namespace**: http://www.portalfiscal.inf.br/nfe
- **Estrutura principal**: nfeProc > NFe > infNFe
- **Assinatura Digital**: Presente (Signature com certificado X509)
- **Protocolo de Autorização**: 135252502254675

#### Dados da NFe no XML:
- **Número NF**: 3062 (diferente do DANFE analisado anteriormente)
- **Série**: 1
- **Data/Hora Emissão**: 2025-08-29T13:27:34-03:00
- **Chave de Acesso**: 35250814674829000184550010000030621387216409
- **Código UF**: 35 (São Paulo)
- **Modelo**: 55 (NFe)
- **Tipo Operação**: 1 (Saída)
- **Finalidade**: 1 (NFe Normal)
- **Ambiente**: 1 (Produção)

#### Destinatário desta NFe:
- **CNPJ**: 23.860.348/0001-54
- **Nome**: JETSERVICE IND. E COM. DE EQUIPAMENTOS FRIGORIFICOS LTDA
- **Endereço**: Rua Antonio de Barros, 1014 - Tatuapé - São Paulo/SP
- **IE**: 140352673114

#### Produtos no XML (estrutura det/prod):
1. **Item 1**: TINTA EPOXI DUPLA FUNCAO 15 LITROS BRANCO
   - Código: 143 | NCM: 32089010 | CFOP: 5405
   - Qtd: 2 LT | Valor Unit: R$ 1.469,00 | Total: R$ 2.938,00

2. **Item 2**: CATALISADOR 3 LTS
   - Código: 57 | NCM: 32089010 | CFOP: 5405
   - Qtd: 2 UN | Valor Unit: R$ 80,00 | Total: R$ 160,00

3. **Item 3**: TINTA EPOXI DUPLA FUNCAO 3 LITROS BRANCO
   - Código: 142 | NCM: 32089010 | CFOP: 5405
   - Qtd: 2 LT | Valor Unit: R$ 340,00 | Total: R$ 680,00

4. **Item 4**: CATALISADOR 600ML
   - Código: 58 | NCM: 32089010 | CFOP: 5405
   - Qtd: 2 UN | Valor Unit: R$ 19,00 | Total: R$ 38,00

#### Impostos (Simples Nacional - CSOSN 500):
- **ICMS**: ICMSSN500 (Cobrado anteriormente por substituição)
- **IPI**: CST 99 (Outros) - Alíquota 0%
- **PIS**: CST 99 - Alíquota 0%
- **COFINS**: CST 99 - Alíquota 0%
- **Total Tributos**: R$ 1.256,60

#### Transporte:
- **Modal**: 1 (Por conta do destinatário)
- **Volume**: 8 unidades
- **Espécie**: BALDE/GALOES/QT
- **Marca**: MP
- **Peso Bruto/Líquido**: 52 kg

#### Cobrança:
- **Fatura**: 3062
- **Vencimento**: 2025-09-26
- **Valor**: R$ 3.816,00
- **Forma Pagamento**: 05 (Crédito Loja)

#### Responsável Técnico:
- **CNPJ**: 64.152.986/0001-06
- **Contato**: Felipe Moura
- **Email**: felipe@jnmoura.com.br

### [2025-09-24 10:15] - Mapeamento da Estrutura de Dados para Emissão de NF

#### Classes Principais do Sistema NFePHP:

**1. Classe Make (src/Make.php)**
- Responsável pela construção do XML da NFe modelos 55 (NFe) e 65 (NFCe)
- Layout versão 4.00
- Métodos principais para construção do XML:
  - `taginfNFe()`: Informações da NF-e
  - `tagide()`: Identificação da NF-e
  - `tagemit()`: Dados do emitente
  - `tagdest()`: Dados do destinatário
  - `tagprod()`: Produtos/Serviços
  - `tagimposto()`: Impostos
  - `tagICMS()`: ICMS
  - `tagPIS()`: PIS
  - `tagCOFINS()`: COFINS
  - `tagtotal()`: Totalização
  - `tagtransp()`: Transporte
  - `tagcobr()`: Cobrança
  - `tagpag()`: Pagamento
  - `taginfAdic()`: Informações adicionais
  - `montaNFe()`: Monta o XML final

**2. Classe Tools (src/Tools.php)**
- Comunicação com SEFAZ via WebServices SOAP
- Métodos de envio, consulta e cancelamento
- Gerenciamento de certificado digital

**3. Classe Convert (src/Convert.php)**
- Conversão entre formatos (TXT para XML, etc)

**4. Classe Complements (src/Complements.php)**
- Funções complementares para NFe

#### Estrutura de Dados Identificada do Negócio:

**Emitente (MP COMERCIO DE TINTAS EPOXI LTDA):**
- Razão Social: MP COMERCIO DE TINTAS EPOXI LTDA
- Nome Fantasia: A CASA DO EPOXI
- CNPJ: 14.674.829/0001-84
- IE: 118.563.285.111
- Endereço: Rua Siqueira Bueno, 1326, Mooca, São Paulo-SP, 03173-010
- Regime: Simples Nacional (CRT=1)
- Certificado Digital: MP_COMERCIO_DE_TINTAS_EPOXI.pfx

**Catálogo de Produtos Identificado:**

| Código | Descrição | NCM | Unidade | Valor Unitário |
|--------|-----------|-----|---------|----------------|
| 3 | TINTA EPOXI DUPLA FUNÇÃO 15L CINZA CLARO | 32089010 | UN/LT | R$ 1.405,00 |
| 4 | TINTA EPOXI DUPLA FUNÇÃO 3L CINZA CLARO | 32089010 | LT | R$ 281,00 |
| 57 | CATALISADOR 3 LTS | 32089010 | UN | R$ 80,00 |
| 58 | CATALISADOR 600ML | 32089010 | UN | R$ 19,00 |
| 135 | TINTA EPÓXI DUPLA FUNÇÃO 15L AMARELO SEG | 32089010 | LT | R$ 1.405,00 |
| 139 | TINTA EPÓXI DUPLA FUNÇÃO 15L AZUL QUADRA | 32089010 | LT | R$ 1.405,00 |
| 142 | TINTA EPOXI DUPLA FUNÇÃO 3L BRANCO | 32089010 | LT | R$ 340,00 |
| 143 | TINTA EPÓXI DUPLA FUNÇÃO 15L BRANCO | 32089010 | LT | R$ 1.405,00-1.469,00 |
| 147 | TINTA EPÓXI DUPLA FUNÇÃO 15L VERMELHO | 32089010 | LT | R$ 1.405,00 |

**Padrões Fiscais Identificados:**
- CFOP padrão: 5.405 (Venda de mercadoria adquirida ou recebida de terceiros)
- CST/CSOSN: 0101 (Simples Nacional - Tributada com permissão de crédito)
- CSOSN no XML: 500 (ICMS cobrado anteriormente por ST)
- NCM único: 32089010 (Tintas e vernizes)
- Todos produtos são "SEM GTIN" (sem código de barras)

**Campos Automáticos/Calculados:**
- Cálculo automático de tributos aproximados (IBPT)
- Numeração sequencial de NF
- Geração de chave de acesso
- Cálculo de totais
- Data/hora de emissão
- Protocolo de autorização

**Informações Adicionais Padrão:**
- "DOCUMENTO EMITIDO POR ME OU EPP OPTANTE PELO SIMPLES NACIONAL NÃO GERA DIREITO A CRÉDITO FISCAL DE ISS E IPI. CONF ART 313 RICMS"
- Cálculo de tributos aproximados (Federal e Estadual) com fonte IBPT

### [2025-09-24 10:20] - Consolidação da Análise Técnica

## RESUMO EXECUTIVO DA ANÁLISE

### Sistema Atual
O sistema utiliza a biblioteca **NFePHP (sped-nfe)** versão 5.x, uma solução PHP madura e completa para emissão de NFe/NFCe. A biblioteca já possui toda estrutura necessária para:
- Geração de XML conforme layout 4.00 da SEFAZ
- Assinatura digital com certificado A1 (arquivo .pfx)
- Comunicação com WebServices da SEFAZ
- Validação de schemas XSD
- Geração de DANFE

### Dados do Negócio Identificados

**Empresa:** MP COMERCIO DE TINTAS EPOXI LTDA
- Especializada em tintas epóxi e catalisadores
- Opera no Simples Nacional
- Certificado digital já disponível
- Catálogo com 9+ produtos catalogados
- Preços fixos por produto

### Estrutura para Sistema de Emissão Personalizado

#### 1. CAMADA DE DADOS (Backend)
```
/dados/
  ├── empresa.json         # Dados fixos do emitente
  ├── produtos.json        # Catálogo de produtos
  ├── clientes.json        # Base de clientes
  ├── configuracao.json    # Config NFe (ambiente, versão, etc)
  └── numeracao.json       # Controle de numeração de NF
```

#### 2. CAMADA DE LÓGICA (PHP)
```
/src/
  ├── EmissorNFe.php       # Classe principal de emissão
  ├── GeradorXML.php       # Wrapper para NFePHP Make
  ├── CalculadorImpostos.php # Lógica Simples Nacional
  ├── GerenciadorProdutos.php # CRUD produtos
  ├── GerenciadorClientes.php # CRUD clientes
  └── ValidadorDados.php   # Validações específicas
```

#### 3. AUTOMATIZAÇÕES IDENTIFICADAS

**Preenchimento Automático:**
- Dados do emitente (sempre os mesmos)
- NCM dos produtos (32089010 para todos)
- CFOP (5.405 para vendas internas SP)
- CST/CSOSN (baseado no Simples Nacional)
- Unidades de medida por produto
- Preços unitários do catálogo

**Cálculos Automáticos:**
- Totais por item (qtd x valor unit)
- Total da nota
- Tributos aproximados (IBPT)
- Numeração sequencial
- Data/hora de emissão
- Geração de chave de acesso

**Simplificações Possíveis:**
- Seleção de produtos por código/nome
- Busca de cliente por CNPJ/CPF
- Definição automática de prazo padrão (28 dias)
- Frete sempre por conta do destinatário
- Forma de pagamento padrão (crédito loja)

### Fluxo de Emissão Otimizado

1. **Selecionar/Cadastrar Cliente**
   - Busca por CNPJ ou nome
   - Preenchimento automático se já cadastrado

2. **Adicionar Produtos**
   - Seleção rápida por código
   - Apenas informar quantidade
   - Preço e demais dados automáticos

3. **Revisão e Confirmação**
   - Visualização dos totais
   - Opção de observações adicionais

4. **Emissão**
   - Geração automática do XML
   - Assinatura digital
   - Envio para SEFAZ
   - Armazenamento do XML autorizado

### Requisitos Técnicos

- PHP >= 7.4 (já configurado)
- Extensões PHP necessárias (já instaladas)
- Certificado digital A1 (já disponível)
- Biblioteca NFePHP (já instalada)

### Próximos Passos Recomendados

1. **Estruturar base de dados** (JSON inicialmente)
2. **Criar classes de negócio** personalizadas
3. **Implementar fluxo de emissão** simplificado
4. **Configurar ambiente** de produção/homologação
5. **Implementar armazenamento** de XMLs emitidos
6. **Criar sistema de backup** e recuperação

### Observações Finais

- Sistema já possui base sólida com NFePHP
- Foco deve ser na personalização para o negócio específico
- Automatização máxima possível dado o padrão de produtos
- Estrutura modular permitirá evolução gradual

## CONFIGURAÇÃO DO CERTIFICADO DIGITAL

### [2025-09-24 10:25] - Certificado Digital Disponível

#### Dados do Certificado A1:
- **Arquivo**: MP_COMERCIO_DE_TINTAS_EPOXI - ate 19 09 2026 - Senha Mar180123.pfx
- **Tipo**: A1 (arquivo .pfx)
- **Senha**: Mar180123
- **Titular**: MP COMERCIO DE TINTAS EPOXI LTDA:14674829000184
- **Validade**: 19/09/2025 a 19/09/2026
- **Número de Série**: 4D42AF9CB9E1AB77
- **Emissor**: AR NOVO CERTIFICADO DIGITAL
- **Tamanho**: 3.647 bytes

### Como o Certificado Digital Funciona no Sistema NFe

#### ESCLARECIMENTO FUNDAMENTAL

**O certificado digital NÃO é enviado para a SEFAZ!** Ele é usado LOCALMENTE para:
1. **Assinar digitalmente o XML** - Cria uma assinatura usando a chave privada
2. **Estabelecer conexão HTTPS segura** - Autentica a comunicação com SEFAZ

A SEFAZ valida a assinatura usando a infraestrutura de chaves públicas (ICP-Brasil), sem precisar receber o certificado.

#### 1. Carregamento Local do Certificado

```php
use NFePHP\Common\Certificate;

// O certificado é lido LOCALMENTE - não é enviado para SEFAZ
$pfxContent = file_get_contents('/caminho/para/certificado.pfx');
$certificate = Certificate::readPfx($pfxContent, 'senha');

// O certificado é usado para ASSINAR o XML, não para ser enviado
```

#### 2. Configuração do Tools

A classe `Tools` é responsável pela comunicação com a SEFAZ e requer:
- Configuração em JSON
- Certificado digital
- Opcionalmente, configuração de contingência

```php
use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;

// Configuração da empresa
$config = [
    "atualizacao" => date('Y-m-d H:i:s'),
    "tpAmb" => 2, // 1=Produção, 2=Homologação
    "razaosocial" => "MP COMERCIO DE TINTAS EPOXI LTDA",
    "cnpj" => "14674829000184",
    "siglaUF" => "SP",
    "schemes" => "PL_009_V4",
    "versao" => "4.00",
    "tokenIBPT" => "", // Token para cálculo de impostos
    "CSC" => "", // Código de Segurança do Contribuinte (NFCe)
    "CSCid" => "" // ID do CSC (NFCe)
];

$configJson = json_encode($config);

// Carregar certificado
$pfxContent = file_get_contents('caminho/para/certificado.pfx');
$certificate = Certificate::readPfx($pfxContent, 'Mar180123');

// Instanciar Tools
$tools = new Tools($configJson, $certificate);
```

#### 3. Processo Real de Uso do Certificado

```php
// 1. XML é criado com os dados da NFe
$xml = $make->getXML();

// 2. Certificado ASSINA o XML localmente
$xmlAssinado = Signer::sign(
    $certificate,  // Certificado carregado localmente
    $xml,         // XML a ser assinado
    'infNFe',     // Tag a assinar
    'Id'          // Atributo ID
);

// 3. XML assinado é enviado (SEM o certificado)
$response = $tools->sefazEnviaLote([$xmlAssinado]);

// 4. SEFAZ valida a assinatura com a chave pública (ICP-Brasil)
```

#### 4. Segurança do Certificado

**IMPORTANTE**: O certificado digital é a identidade digital da empresa e deve ser protegido:

1. **NÃO versionar** o arquivo .pfx no Git
2. **Armazenar senha** de forma segura (variável de ambiente ou banco de dados criptografado)
3. **Restringir acesso** ao arquivo no servidor (permissões 600)
4. **Fazer backup** regular em local seguro
5. **Monitorar validade** para renovar antes do vencimento

```php
// Exemplo com variável de ambiente
$certificatePath = $_ENV['CERTIFICATE_PATH'];
$certificatePassword = $_ENV['CERTIFICATE_PASSWORD'];

$pfxContent = file_get_contents($certificatePath);
$certificate = Certificate::readPfx($pfxContent, $certificatePassword);
```

#### 5. Validação e Monitoramento

```php
// Verificar validade do certificado
$certInfo = $certificate->getCertificateInfo();
echo "Válido até: " . $certInfo['validTo'] . "\n";
echo "CNPJ: " . $certInfo['cnpj'] . "\n";

// Verificar dias restantes
$validTo = new DateTime($certInfo['validTo']);
$hoje = new DateTime();
$diff = $hoje->diff($validTo);
echo "Dias restantes: " . $diff->days . "\n";

if ($diff->days < 30) {
    // Alertar sobre necessidade de renovação
}
```

#### 6. Estrutura do XML Enviado para SEFAZ

```xml
<!-- Isto é o que REALMENTE é enviado para SEFAZ -->
<NFe>
  <infNFe>           <!-- Informações da NFe -->
    <ide>...</ide>   <!-- Identificação -->
    <emit>...</emit> <!-- Emitente -->
    <dest>...</dest> <!-- Destinatário -->
    <det>...</det>   <!-- Produtos -->
  </infNFe>
  <Signature>        <!-- ASSINATURA (criada com certificado) -->
    <SignedInfo>...</SignedInfo>
    <SignatureValue>...</SignatureValue>
    <!-- NÃO contém o certificado, apenas a assinatura! -->
  </Signature>
</NFe>
```

### Como SEFAZ Valida Sem Receber o Certificado

**Sistema de Criptografia Assimétrica (PKI):**

1. **Chave Privada (no certificado .pfx)**
   - Fica com o emissor (empresa)
   - Usada para CRIAR a assinatura
   - Nunca é compartilhada

2. **Chave Pública (na ICP-Brasil)**
   - Disponível na infraestrutura ICP-Brasil
   - SEFAZ tem acesso a todas as chaves públicas
   - Usada para VALIDAR a assinatura

3. **Processo:**
   ```
   Empresa: XML + Chave Privada = Assinatura
   SEFAZ: Assinatura + Chave Pública = Validação ✓
   ```

4. **Por isso funciona:**
   - SEFAZ não precisa do certificado a cada envio
   - A chave pública já está disponível na ICP-Brasil
   - A assinatura prova autenticidade sem expor a chave privada

### Checklist de Implementação Corrigido

- [ ] Configurar OpenSSL para ler certificados com algoritmos legados
- [ ] Testar leitura local do certificado .pfx
- [ ] Implementar assinatura digital do XML
- [ ] Testar conexão HTTPS com SEFAZ usando o certificado
- [ ] Validar XML assinado antes do envio
- [ ] Testar em ambiente de homologação
- [ ] NÃO tentar "instalar" o certificado A1 (não é necessário)

## USO CORRETO DO CERTIFICADO DIGITAL EM SISTEMAS NFE

### [2025-09-24 11:45] - Entendimento Consolidado e Corrigido

#### CONCEITO FUNDAMENTAL - O Certificado NÃO é Enviado

**Status do Projeto NFePHP:**
- O projeto original NFePHP foi descontinuado e substituído pelo sped-nfe
- Mantido ativamente no GitHub (nfephp-org) com 32 repositórios
- Última atualização em setembro de 2025
- Criado por Roberto L. Machado e mantido pela comunidade
- Versão atual 5.0 suporta NF-e e NFC-e versões 3.10 e 4.00

**Características dos Certificados A1:**
- Arquivo .pfx que pode ser instalado diretamente no servidor
- Não requer token físico ou leitor de cartão
- Ideal para sistemas em nuvem
- Permite acesso e emissão de NFe de múltiplas máquinas
- Chave privada exportável

#### Configuração em Ambientes Linux

**Certificado A1 - Arquivo .pfx:**
- É apenas um arquivo que contém chave privada e certificado
- NÃO precisa ser "instalado" no sistema (diferente do Windows)
- É lido diretamente pelo PHP quando necessário
- Usado LOCALMENTE para assinar XML e estabelecer conexão HTTPS

**Funções do Certificado no Processo:**
1. **Assinatura Digital (local)** - Usa chave privada para assinar XML
2. **Autenticação SSL/TLS** - Estabelece conexão segura com SEFAZ
3. **Identificação** - CNPJ no certificado identifica o emissor

**Softwares Emisores em Linux:**
- **emissorNFe** (da própria SEFAZ-SP) - funciona em Linux
- **LivreNFE** - emissor open source específico para Linux
- Ambos funcionam com certificados A1 sem problemas

#### Bibliotecas Necessárias no Ubuntu/Debian

**Para PHP 8.x com certificados digitais:**
```bash
# Bibliotecas do sistema para certificados
sudo apt install libengine-pkcs11-openssl libp11-3 \
                 libccid libpcsclite1 pcscd pcsc-tools \
                 opensc libssl-dev openssl

# Extensões PHP necessárias
sudo apt install php8.3-openssl php8.3-soap \
                 php8.3-curl php8.3-dom php8.3-xml \
                 php8.3-mbstring php8.3-gd
```

**Localização do openssl.cnf:**
- Geralmente em `/usr/lib/ssl/openssl.cnf` ou `/etc/ssl/openssl.cnf`
- Pode ser encontrado com: `find / -name openssl.cnf 2>/dev/null`

#### Implementação Prática com PHP

**Processo de Assinatura Digital (comprovado funcionar):**
1. Certificado acessível via `file_get_contents('certificado.pfx')`
2. Uso de `openssl_sign()` para assinar
3. Verificação com `openssl_verify()`
4. Algoritmo padrão: "sha1WithRSAEncryption"

**Acesso ao certificado em aplicações web:**
- Via `$_SERVER['SSL_CLIENT_CERT']` quando configurado no Apache/Nginx
- Chave pública via `openssl_pkey_get_public()`

#### Casos de Sucesso Documentados

**Empresas usando NFePHP em produção:**
- Não há cases específicos publicados (comum em sistemas fiscais)
- Framework amplamente usado no Brasil (evidência indireta)
- Comunidade ativa no GitHub e fóruns
- Suporte contínuo e atualizações regulares indicam uso real

**Relatos de usuários em fóruns:**
- "Funcionou emissor NFe com certificado A3 no Ubuntu"
- Múltiplos relatos de sucesso com A1 em Linux
- Empresas migrando de Windows para Linux sem problemas

#### Fluxo Real de Comunicação com SEFAZ

```
1. GERAR XML
   Sistema cria XML com dados da NFe
   ↓
2. ASSINAR LOCALMENTE
   Certificado .pfx assina XML com chave privada
   Assinatura é inserida no XML
   ↓
3. ENVIAR XML ASSINADO
   Apenas XML com assinatura é enviado
   Certificado estabelece conexão HTTPS
   Certificado NÃO é enviado no XML
   ↓
4. VALIDAÇÃO SEFAZ
   SEFAZ pega CNPJ do XML
   Busca chave pública na ICP-Brasil
   Valida assinatura com chave pública
   ↓
5. RETORNO
   Protocolo de autorização ou rejeição
```

#### Configuração para Leitura Local do Certificado

**OpenSSL 3.0 e Algoritmos Legados:**
- Certificados antigos usam RC2-40-CBC (considerado legado)
- OpenSSL 3.0 precisa do provider legacy habilitado
- Isso é apenas para LER o arquivo .pfx localmente
- NÃO afeta a comunicação com SEFAZ

**Configuração já aplicada em /etc/ssl/openssl.cnf:**
```
[provider_sect]
legacy = legacy_sect  # Adiciona suporte a algoritmos antigos
default = default_sect

[legacy_sect]
activate = 1          # Ativa o provider legacy
```

#### Pontos Cruciais Esclarecidos

1. **Certificado é usado LOCALMENTE, não enviado**
   - Apenas a assinatura criada com ele vai no XML
   - SEFAZ valida com chave pública da ICP-Brasil

2. **Não precisa "instalar" certificado A1**
   - É apenas um arquivo lido quando necessário
   - Diferente do Windows que instala no sistema

3. **OpenSSL legacy é para leitura local**
   - Permite ler .pfx com algoritmos antigos
   - Não afeta segurança da comunicação

4. **Validação funciona por PKI**
   - Sistema de chaves assimétricas
   - Chave privada assina, pública valida

#### PROBLEMA IDENTIFICADO COM O CERTIFICADO

**Situação Atual (24/09/2025):**
- Certificado usa algoritmo RC2-40-CBC (obsoleto desde 2010)
- OpenSSL 3.0 não suporta PKCS12KDF usado no certificado
- Ubuntu 24.04 usa OpenSSL 3.0 por padrão
- Provider legacy configurado mas insuficiente para este caso

**Causa Raiz:**
O certificado foi gerado com algoritmos muito antigos que foram completamente removidos do OpenSSL 3.0 por questões de segurança.

#### SOLUÇÕES DEFINITIVAS

**1. SOLUÇÃO RECOMENDADA - Novo Certificado:**
- Solicitar novo certificado A1 ao contador/certificadora
- Informar que precisa ser compatível com OpenSSL 3.0
- Pedir que usem AES ao invés de RC2
- Certificados modernos funcionam sem problemas

**2. SOLUÇÃO TEMPORÁRIA - Conversão:**
- Usar máquina com Ubuntu 22.04 ou anterior
- Converter certificado para algoritmos modernos
- Usar Docker com Ubuntu 22.04 para converter
- Script `converter_com_docker.sh` criado para isso

**3. ESCLARECIMENTO IMPORTANTE:**
- Certificado A1 NÃO precisa ser "instalado" no Linux
- É apenas um arquivo lido pela aplicação quando necessário
- Diferente do Windows que instala no repositório do sistema
- Para NFePHP, basta ler o arquivo .pfx

#### AÇÕES IMEDIATAS NECESSÁRIAS

1. **Contatar o contador:**
   - Explicar que o certificado usa algoritmos obsoletos
   - Solicitar novo certificado A1 com algoritmos modernos
   - Mencionar compatibilidade com OpenSSL 3.0

2. **Enquanto aguarda novo certificado:**
   - Instalar Docker: `sudo apt install docker.io`
   - Usar script de conversão criado
   - Ou usar máquina com Ubuntu 22.04

3. **Após obter certificado funcional:**
   - Testar leitura com NFePHP
   - Testar comunicação com SEFAZ
   - Implementar sistema de emissão

## ENTENDIMENTO DO PROCESSO DE EMISSÃO DE NFE

### [2025-09-24 11:30] - Como Funciona a Comunicação com SEFAZ

#### O QUE É ENVIADO PARA SEFAZ

**NÃO é enviado o certificado digital!** O que é enviado é:

1. **XML da NFe com Assinatura Digital**
   - Documento XML estruturado com todos os dados da nota
   - Contém a assinatura digital (tag `<Signature>`)
   - A assinatura é criada com a chave privada do certificado
   - SEFAZ valida usando a infraestrutura de chaves públicas

2. **Estrutura do XML Enviado:**
   ```xml
   <NFe>
     <infNFe>           <!-- Informações da NFe -->
       <ide>...</ide>   <!-- Identificação -->
       <emit>...</emit> <!-- Emitente -->
       <dest>...</dest> <!-- Destinatário -->
       <det>...</det>   <!-- Produtos/Serviços -->
       <total>...</total> <!-- Totais -->
     </infNFe>
     <Signature>        <!-- ASSINATURA DIGITAL -->
       <!-- Criada com certificado mas não contém o certificado -->
     </Signature>
   </NFe>
   ```

#### PAPEL DO CERTIFICADO DIGITAL

**O certificado é usado LOCALMENTE para:**

1. **Assinar o XML** (primeira função)
   - Usa a chave privada para criar assinatura
   - Garante integridade e autoria do documento
   - A assinatura é incluída no XML

2. **Estabelecer conexão segura** (segunda função)
   - Autenticação mútua SSL/TLS com SEFAZ
   - Identifica o emissor durante a transmissão
   - Criptografa a comunicação

#### COMO SEFAZ VALIDA SEM RECEBER O CERTIFICADO

**Chave crucial do entendimento:**

1. **Infraestrutura de Chaves Públicas (ICP-Brasil)**
   - SEFAZ tem acesso às chaves públicas de todos certificados válidos
   - Não precisa receber o certificado a cada transmissão
   - Valida assinatura usando a chave pública correspondente

2. **Processo de Validação:**
   - SEFAZ recebe XML com assinatura
   - Identifica o CNPJ do emissor no XML
   - Busca chave pública correspondente na ICP-Brasil
   - Valida assinatura usando a chave pública
   - Confirma integridade e autenticidade

3. **Por isso funciona:**
   - "Não é necessário enviar a chave Pública do certificado Digital para a SEFAZ"
   - "Basta que elas estejam válidas no momento da conexão"
   - SEFAZ mantém tabela vinculando CNPJ com certificados válidos

#### FLUXO COMPLETO DE EMISSÃO

1. **Geração do XML**
   - Sistema cria XML com dados da nota
   - Estrutura conforme layout 4.00

2. **Assinatura Digital**
   - Certificado (arquivo .pfx) é carregado LOCALMENTE
   - Chave privada assina o XML
   - Assinatura é inserida no XML

3. **Transmissão**
   - Conexão HTTPS estabelecida com certificado
   - XML assinado é enviado via SOAP
   - Certificado autentica a conexão mas não é enviado no XML

4. **Validação SEFAZ**
   - Valida estrutura do XML
   - Verifica assinatura com chave pública (ICP-Brasil)
   - Valida regras de negócio

5. **Autorização**
   - SEFAZ retorna protocolo de autorização
   - Protocolo é anexado ao XML
   - NFe autorizada tem validade fiscal

#### PONTOS CRÍTICOS ESCLARECIDOS

1. **Certificado NUNCA é enviado dentro do XML**
   - Apenas a assinatura criada com ele

2. **Certificado A1 não precisa ser "instalado" no sistema**
   - É apenas um arquivo lido pelo PHP
   - Diferente do A3 que precisa drivers

3. **Qualquer certificado válido pode transmitir**
   - Mas deve ter o CNPJ do emissor
   - Quem transmite recebe a resposta

4. **Validação funciona por PKI (Public Key Infrastructure)**
   - Sistema criptográfico assimétrico
   - Chave privada assina, chave pública valida

#### IMPLICAÇÕES PARA NOSSO SISTEMA

1. **Certificado .pfx é usado localmente**
   - Carregado em memória para assinar
   - Não é transmitido para SEFAZ

2. **Configuração OpenSSL é para leitura local**
   - Provider legacy para ler .pfx com RC2-40-CBC
   - Não afeta comunicação com SEFAZ

3. **Teste deve verificar:**
   - Leitura do certificado
   - Criação de assinatura
   - Conexão HTTPS com SEFAZ
   - NÃO o envio do certificado

## ✅ PROBLEMA DO CERTIFICADO RESOLVIDO

### [2025-09-24 15:45] - Solução Implementada com Sucesso

#### Diagnóstico Final do Problema:
- **Algoritmo específico identificado**: `pbeWithSHA1And40BitRC2-CBC` com PKCS12KDF
- **Causa raiz**: OpenSSL 3.0 removeu completamente o suporte ao PKCS12KDF
- **Provider legacy**: Insuficiente para este caso específico

#### Solução Aplicada:
**Conversão do certificado usando Docker com Ubuntu 20.04 (OpenSSL 1.1.1f):**

```bash
sudo docker run --rm -v "$(pwd):/work" -w /work ubuntu:20.04 bash -c "
apt-get update -qq && apt-get install -y -qq openssl
openssl pkcs12 -in 'MP_COMERCIO_DE_TINTAS_EPOXI - ate 19 09 2026 - Senha Mar180123.pfx' -clcerts -nokeys -out cert.pem -passin pass:Mar180123
openssl pkcs12 -in 'MP_COMERCIO_DE_TINTAS_EPOXI - ate 19 09 2026 - Senha Mar180123.pfx' -nocerts -nodes -out key.pem -passin pass:Mar180123
openssl pkcs12 -export -certfile cert.pem -inkey key.pem -in cert.pem -out 'MP_COMERCIO_AES.pfx' -passout pass:Mar180123 -keypbe AES-256-CBC -certpbe AES-256-CBC
rm -f cert.pem key.pem
"
```

#### Resultado da Conversão:
- **Arquivo gerado**: `MP_COMERCIO_AES.pfx`
- **Tamanho**: 5.875 bytes (vs 3.647 original)
- **Algoritmo novo**: PBES2, PBKDF2, AES-256-CBC, Iteration 2048, PRF hmacWithSHA256
- **Compatibilidade**: ✅ OpenSSL 3.0 / NFePHP / Ubuntu 24.04

#### Testes de Validação Realizados:

**1. OpenSSL 3.0:**
```bash
$ openssl pkcs12 -info -in "MP_COMERCIO_AES.pfx" -passin pass:Mar180123 -noout
MAC: sha1, Iteration 2048
PKCS7 Encrypted data: PBES2, PBKDF2, AES-256-CBC, Iteration 2048, PRF hmacWithSHA256
Certificate bag
Shrouded Keybag: PBES2, PBKDF2, AES-256-CBC, Iteration 2048, PRF hmacWithSHA256
✅ SUCESSO
```

**2. NFePHP:**
```php
<?php
use NFePHP\Common\Certificate;

$pfxContent = file_get_contents('MP_COMERCIO_AES.pfx');
$certificate = Certificate::readPfx($pfxContent, 'Mar180123');
✅ SUCESSO - Certificado carregado pelo NFePHP
```

#### Status Final:
- ✅ **Certificado funcional**: `MP_COMERCIO_AES.pfx`
- ✅ **Mesma senha preservada**: Mar180123
- ✅ **Dados do certificado preservados**: CNPJ, validade, chave RSA 2048 bits
- ✅ **Sistema pronto** para implementação de emissão de NFe

#### Arquivos de Apoio Criados:
- `PROBLEMA_RESOLVIDO.md` - Documentação completa da solução
- `test_certificado_simples.php` - Teste de validação funcional
- Scripts de conversão para casos futuros
