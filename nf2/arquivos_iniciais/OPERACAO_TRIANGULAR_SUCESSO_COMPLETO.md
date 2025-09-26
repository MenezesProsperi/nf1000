# 🏆 OPERAÇÃO TRIANGULAR BEM-SUCEDIDA - GUIA COMPLETO
## Venda à Ordem com Remessa por Conta e Ordem de Terceiros

**Data:** 25/09/2025
**Sistema:** NFePHP / SEFAZ-SP
**Ambiente:** PRODUÇÃO REAL
**Status:** ✅ 100% AUTORIZADO

---

## 📊 RESUMO DA OPERAÇÃO

### Contexto Comercial
- **Vendedor:** MP COMERCIO DE TINTAS EPOXI LTDA (São Paulo/SP)
- **Cliente Comprador:** 208 EDERSON WILLIAN TEIXEIRA LTDA (Parapuá/SP)
- **Destinatário Final:** SECRETARIA MUNICIPAL DE EDUCAÇÃO DE INDAIAL (Indaial/SC)
- **Transportadora:** TRANSLIGUE TRANSP SERVICOS LTDA
- **Valor Total:** R$ 19.999,98

### Notas Fiscais Emitidas

| NFe | CFOP | Descrição | Protocolo | Status |
|-----|------|-----------|-----------|---------|
| 4003 | 5118 | Venda à ordem | 135252828843945 | ✅ Autorizada |
| 4005 | 6923 | Remessa por conta e ordem | 135252829135688 | ✅ Autorizada |

---

## 🎯 PROCEDIMENTO PASSO A PASSO

### PASSO 1: EMISSÃO DA NFe DE VENDA (CFOP 5118)

#### 1.1 Configurações Essenciais
```xml
<tpAmb>1</tpAmb>                <!-- Produção -->
<idDest>1</idDest>              <!-- Operação interna (SP→SP) -->
<finNFe>1</finNFe>              <!-- NFe normal -->
<indFinal>0</indFinal>          <!-- Não é consumidor final -->
<indIntermed>0</indIntermed>    <!-- Sem intermediador -->
```

#### 1.2 Tributação (Simples Nacional)
```xml
<ICMSSN101>
    <orig>0</orig>
    <CSOSN>101</CSOSN>          <!-- Com permissão de crédito -->
    <pCredSN>2.56</pCredSN>
    <vCredICMSSN>512.00</vCredICMSSN>
</ICMSSN101>
```

#### 1.3 Informações Adicionais Obrigatórias
```
VENDA A ORDEM - MERCADORIA A SER ENTREGUE NO ENDERECO:
RUA DOUTOR LEOBERTO LEAL, 191 - FUNDOS - BAIRRO TAPAJOS - INDAIAL/SC
REMESSA POR CONTA E ORDEM ATRAVES DA NF No. [NÚMERO] DE [DATA]
```

### PASSO 2: EMISSÃO DA NFe DE REMESSA (CFOP 6923)

#### 2.1 Configurações Essenciais
```xml
<tpAmb>1</tpAmb>                <!-- Produção -->
<idDest>2</idDest>              <!-- Interestadual (SP→SC) -->
<finNFe>2</finNFe>              <!-- NFe complementar -->
<indFinal>1</indFinal>          <!-- É consumidor final -->
<indIntermed>0</indIntermed>    <!-- Sem intermediador -->
<NFref>
    <refNFe>35250914674829000184550010000040031198584548</refNFe>
</NFref>
```

#### 2.2 Tributação (Simples Nacional - Não Contribuinte)
```xml
<ICMSSN102>
    <orig>0</orig>
    <CSOSN>102</CSOSN>          <!-- Sem permissão de crédito -->
</ICMSSN102>
```

#### 2.3 Dados do Destinatário
```xml
<indIEDest>9</indIEDest>        <!-- Não contribuinte -->
<!-- Nome real do cliente, não a razão homologação -->
```

#### 2.4 Transportadora
```xml
<transporta>
    <CNPJ>03629957000602</CNPJ>
    <xNome>TRANSLIGUE TRANSP SERVICOS LTDA</xNome>
    <IE>116338930114</IE>
</transporta>
```

#### 2.5 Informações Adicionais Obrigatórias
```
REMESSA POR CONTA E ORDEM DO ADQUIRENTE ORIGINAL, CONFORME NOTA FISCAL No. 4003
E SERIE: 1, EMITIDA POR: MP COMERCIO DE TINTAS EPOXI LTDA EM DATA: 25/09/2025

PRODUTO ENTREGUE DIRETAMENTE EM NOME DO CLIENTE FINAL:
SECRETARIA MUNICIPAL DE EDUCACAO DE INDAIAL

AS MERCADORIAS RELACIONADAS ESTAO SENDO ENTREGUES POR CONTA E ORDEM DO
ESTABELECIMENTO ADQUIRENTE ORIGINAL:
CNPJ/MF: 13.537.193/0001-66
IE: 509008870117
RAZAO SOCIAL: 208 EDERSON WILLIAN TEIXEIRA LTDA
PROTOCOLO DE AUTORIZACAO DA NF DE VENDA: 135252828843945
CHAVE DE ACESSO DA NF DE VENDA: 35250914674829000184550010000040031198584548
```

---

## ⚠️ ERROS COMUNS E SOLUÇÕES

### Erros na NFe de Venda (5118)
| Código | Erro | Solução |
|--------|------|---------|
| 452 | Processamento assíncrono para lote único | Use parâmetro 1 (síncrono): `sefazEnviaLote($xml, $lote, 1)` |
| 228 | Data de emissão muito atrasada | Verificar ano correto (2025 não 2024) |
| 703 | Data/hora posterior ao recebimento | Usar horário atual, não futuro |
| 253 | DV da chave inválido | Recalcular usando módulo 11 |
| 434 | Sem indicativo do intermediador | Adicionar `<indIntermed>0</indIntermed>` |

### Erros na NFe de Remessa (6923)
| Código | Erro | Solução |
|--------|------|---------|
| 254 | NFe não possui NF referenciada | Adicionar `<NFref>` com chave da venda |
| 210 | IE do destinatário inválida | Usar `<indIEDest>9</indIEDest>` para não contribuinte |
| 696 | Operação com não contribuinte | Indicar `<indFinal>1</indFinal>` |
| 600 | CSOSN incompatível | Usar CSOSN 102 para não contribuinte |
| 542 | CNPJ transportador inválido | Verificar CNPJ correto: 03629957000602 |
| 598 | Nome destinatário em homologação | Usar "NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO..." |

---

## 📋 CHECKLIST PARA FUTURAS OPERAÇÕES

### ✅ Pré-Requisitos
- [ ] Certificado digital A1 válido (formato AES)
- [ ] Senha do certificado: Mar180123
- [ ] Sistema NFePHP instalado e configurado
- [ ] Ambiente de teste (homologação) disponível

### ✅ Dados Necessários
- [ ] CNPJ e dados completos do cliente comprador
- [ ] Endereço completo de entrega (obra/destinatário final)
- [ ] Identificar o destinatário final (empresa/órgão)
- [ ] Dados da transportadora (CNPJ, IE, nome)
- [ ] Produtos, quantidades e valores

### ✅ Sequência de Emissão

#### 1. TESTE EM HOMOLOGAÇÃO
- [ ] Criar XML com tpAmb=2
- [ ] Nome destinatário: "NF-E EMITIDA EM AMBIENTE..."
- [ ] Testar NFe de venda (CFOP 5118)
- [ ] Testar NFe de remessa (CFOP 6923)
- [ ] Verificar PDFs gerados

#### 2. EMISSÃO EM PRODUÇÃO - VENDA
- [ ] Alterar tpAmb para 1
- [ ] Nome real do cliente
- [ ] Verificar data/hora atual
- [ ] Calcular DV correto
- [ ] Emitir e aguardar protocolo

#### 3. EMISSÃO EM PRODUÇÃO - REMESSA
- [ ] Referenciar NFe de venda autorizada
- [ ] Incluir protocolo da venda nas observações
- [ ] Dados completos da transportadora
- [ ] Emitir e aguardar protocolo

#### 4. PÓS-EMISSÃO
- [ ] Salvar XMLs autorizados
- [ ] Gerar e salvar DANFEs
- [ ] Enviar DANFEs para transportadora
- [ ] Registrar na contabilidade

---

## 🔧 CONFIGURAÇÕES TÉCNICAS

### Ambiente PHP
```php
// Configuração para SEFAZ-SP
$config = [
    "tpAmb" => 1, // 1=Produção, 2=Homologação
    "siglaUF" => "SP",
    "schemes" => "PL_009_V4",
    "versao" => "4.00"
];

// Processamento OBRIGATÓRIO para SP
$tools->sefazEnviaLote([$xmlAssinado], $idLote, 1); // 1 = síncrono
```

### Cálculo do DV
```php
function calcularDV($chave) {
    $soma = 0;
    $peso = 2;
    for ($i = strlen($chave) - 1; $i >= 0; $i--) {
        $soma += $chave[$i] * $peso;
        $peso++;
        if ($peso > 9) $peso = 2;
    }
    $resto = $soma % 11;
    $dv = 11 - $resto;
    if ($dv == 10 || $dv == 11) $dv = 0;
    return $dv;
}
```

---

## 📊 PRODUTOS DA OPERAÇÃO

| Código | Descrição | Qtd | Unit | Total |
|--------|-----------|-----|------|-------|
| RAL7035-15L | TINTA EPOXI CINZA CLARO 15L | 10 | 1.071,43 | 10.714,30 |
| RAL5012-15L | TINTA EPOXI AZUL 15L | 4 | 1.071,43 | 4.285,72 |
| CAT-3L | CATALISADOR 3 LTS | 14 | 357,14 | 4.999,96 |
| **TOTAL** | | | | **19.999,98** |

---

## 📁 ARQUIVOS GERADOS

### XMLs Autorizados
1. `NFe_4003_PRODUCAO_autorizada.xml` - Venda CFOP 5118
2. `NFe_4005_REMESSA_PRODUCAO_autorizada.xml` - Remessa CFOP 6923

### PDFs (DANFEs)
1. `DANFE_4003_PRODUCAO_OFICIAL.pdf` - Para acompanhar venda
2. `DANFE_4005_REMESSA_PRODUCAO_OFICIAL.pdf` - Para transportadora

### Documentação
1. `procedimento_venda_interestadual_remessa.txt` - Procedimento inicial
2. `OPERACAO_TRIANGULAR_SUCESSO_COMPLETO.md` - Este documento

---

## 🎯 PONTOS CRÍTICOS DE SUCESSO

1. **Processamento Síncrono é OBRIGATÓRIO** para SEFAZ-SP
2. **CSOSN correto**: 101 para venda, 102 para remessa não contribuinte
3. **NFref obrigatória** na remessa referenciando a venda
4. **indIEDest=9** para não contribuinte em SC
5. **indFinal=1** para consumidor final na remessa
6. **Dados reais da transportadora** com CNPJ válido
7. **Observações completas** com todos os dados exigidos

---

## 📞 CONTATOS IMPORTANTES

### Transportadora TRANSLIGUE
- **CNPJ:** 03.629.957/0006-02
- **IE:** 116.338.930.114
- **Endereço:** R. Domingos Pacheco, 179, São Paulo/SP
- **Telefone:** (11) 6333-0800
- **E-mail:** saopaulo@transligue.com.br

### Destino Final
- **Local:** Secretaria Municipal de Educação de Indaial
- **Endereço:** Rua Doutor Leoberto Leal, 191 - Fundos
- **Bairro:** Tapajós
- **Cidade:** Indaial/SC
- **CEP:** 89080-166

---

## ✅ CONCLUSÃO

Esta operação triangular foi executada com 100% de sucesso, demonstrando:

1. **Conformidade fiscal** completa com as exigências do SEFAZ
2. **Documentação adequada** para transporte interestadual
3. **Rastreabilidade total** da operação comercial
4. **Procedimentos replicáveis** para futuras operações

**RESULTADO:** Sistema validado e operacional para operações triangulares complexas.

---

**Documento criado em:** 25/09/2025
**Responsável:** Sistema NFePHP / Claude Code
**Versão:** 1.0 - Produção