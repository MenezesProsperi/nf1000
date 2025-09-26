# MODELO DEFINITIVO - OPERAÇÃO TRIANGULAR INTERESTADUAL

## IDENTIFICAÇÃO DA OPERAÇÃO
**Nome:** VENDA À ORDEM COM REMESSA POR CONTA E ORDEM DE TERCEIROS
**Aplicação:** Venda para cliente com CNPJ em SP e entrega em outro estado (SC, PR, etc.)
**Complexidade:** Requer emissão de 2 notas fiscais em sequência

---

## DESCRIÇÃO DA OPERAÇÃO

Esta operação ocorre quando:
1. **Vendedor** (MP Tintas - SP) vende para **Cliente** (empresa em SP)
2. **Cliente** solicita entrega em outro estado (obra/filial em SC)
3. **Vendedor** entrega diretamente no destino final via transportadora

### Notas Fiscais Necessárias:
1. **NFe de VENDA** - CFOP 5118 (Venda de produção do estabelecimento à ordem)
2. **NFe de REMESSA** - CFOP 6923 (Remessa por conta e ordem de terceiros adquirente)

---

## PRIMEIRA NOTA: VENDA À ORDEM (CFOP 5118)

### Especificações Obrigatórias:

#### 1. CONFIGURAÇÕES IDE (Identificação)
- **natOp:** "Venda à ordem"
- **CFOP:** 5118
- **idDest:** 1 (operação interna - SP para SP)
- **finNFe:** 1 (NFe normal)
- **indFinal:** 0 (NÃO é consumidor final)
- **indPres:** 3 (venda não presencial)
- **indIntermed:** 0 (sem intermediador)
- **tpAmb:** 1 (produção)

#### 2. DESTINATÁRIO
- Usar dados do CLIENTE COMPRADOR (não o local de entrega)
- **indIEDest:** 1 (contribuinte ICMS)
- Incluir IE do cliente

#### 3. TRIBUTAÇÃO (Simples Nacional)
- **ICMSSN101** - Tributado com permissão de crédito
- **CSOSN:** 101
- **pCredSN:** 2.56
- Calcular vCredICMSSN

#### 4. INFORMAÇÕES ADICIONAIS OBRIGATÓRIAS
```
VENDA A ORDEM - MERCADORIA A SER ENTREGUE NO ENDERECO:
[ENDEREÇO COMPLETO DE ENTREGA]
REMESSA POR CONTA E ORDEM ATRAVES DA NF No. [NÚMERO] DE [DATA]
```

### XML COMPLETO APROVADO - NFe 4003 (PRODUÇÃO)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
  <infNFe Id="NFe35250914674829000184550010000040031198584548" versao="4.00">
    <ide>
      <cUF>35</cUF>
      <cNF>19858454</cNF>
      <natOp>Venda à ordem</natOp>
      <mod>55</mod>
      <serie>1</serie>
      <nNF>4003</nNF>
      <dhEmi>2025-09-25T11:25:00-03:00</dhEmi>
      <tpNF>1</tpNF>
      <idDest>1</idDest>
      <cMunFG>3550308</cMunFG>
      <tpImp>1</tpImp>
      <tpEmis>1</tpEmis>
      <cDV>8</cDV>
      <tpAmb>1</tpAmb>
      <finNFe>1</finNFe>
      <indFinal>0</indFinal>
      <indPres>3</indPres>
      <indIntermed>0</indIntermed>
      <procEmi>0</procEmi>
      <verProc>1.0</verProc>
    </ide>
    <emit>
      <CNPJ>14674829000184</CNPJ>
      <xNome>MP COMERCIO DE TINTAS EPOXI LTDA</xNome>
      <xFant>A CASA DO EPOXI</xFant>
      <enderEmit>
        <xLgr>Rua Siqueira Bueno</xLgr>
        <nro>1326</nro>
        <xBairro>Mooca</xBairro>
        <cMun>3550308</cMun>
        <xMun>São Paulo</xMun>
        <UF>SP</UF>
        <CEP>03173010</CEP>
        <cPais>1058</cPais>
        <xPais>BRASIL</xPais>
      </enderEmit>
      <IE>118563285111</IE>
      <CRT>1</CRT>
    </emit>
    <dest>
      <CNPJ>13537193000166</CNPJ>
      <xNome>208 EDERSON WILLIAN TEIXEIRA LTDA</xNome>
      <enderDest>
        <xLgr>RUA RIO DE JANEIRO</xLgr>
        <nro>870</nro>
        <xCpl>FUNDOS</xCpl>
        <xBairro>CENTRO</xBairro>
        <cMun>3536208</cMun>
        <xMun>PARAPUA</xMun>
        <UF>SP</UF>
        <CEP>17730000</CEP>
        <cPais>1058</cPais>
        <xPais>BRASIL</xPais>
        <fone>1197383680</fone>
      </enderDest>
      <indIEDest>1</indIEDest>
      <IE>509008870117</IE>
      <email>comercial@dmbconstrutora.com.br</email>
    </dest>
    <det nItem="1">
      <prod>
        <cProd>RAL7035-15L</cProd>
        <cEAN>SEM GTIN</cEAN>
        <xProd>TINTA EPOXI DUPLA FUNCAO 15L CINZA CLARO</xProd>
        <NCM>32089010</NCM>
        <CFOP>5118</CFOP>
        <uCom>UN</uCom>
        <qCom>10.0000</qCom>
        <vUnCom>1071.4300</vUnCom>
        <vProd>10714.30</vProd>
        <cEANTrib>SEM GTIN</cEANTrib>
        <uTrib>UN</uTrib>
        <qTrib>10.0000</qTrib>
        <vUnTrib>1071.4300</vUnTrib>
        <indTot>1</indTot>
      </prod>
      <imposto>
        <ICMS>
          <ICMSSN101>
            <orig>0</orig>
            <CSOSN>101</CSOSN>
            <pCredSN>2.56</pCredSN>
            <vCredICMSSN>274.29</vCredICMSSN>
          </ICMSSN101>
        </ICMS>
        <IPI>
          <cEnq>999</cEnq>
          <IPITrib>
            <CST>99</CST>
            <vBC>10714.30</vBC>
            <pIPI>0.0000</pIPI>
            <vIPI>0.00</vIPI>
          </IPITrib>
        </IPI>
        <PIS>
          <PISOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pPIS>0.0000</pPIS>
            <vPIS>0.00</vPIS>
          </PISOutr>
        </PIS>
        <COFINS>
          <COFINSOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pCOFINS>0.0000</pCOFINS>
            <vCOFINS>0.00</vCOFINS>
          </COFINSOutr>
        </COFINS>
      </imposto>
    </det>
    <det nItem="2">
      <prod>
        <cProd>RAL5012-15L</cProd>
        <cEAN>SEM GTIN</cEAN>
        <xProd>TINTA EPOXI DUPLA FUNCAO 15L AZUL</xProd>
        <NCM>32089010</NCM>
        <CFOP>5118</CFOP>
        <uCom>UN</uCom>
        <qCom>4.0000</qCom>
        <vUnCom>1071.4300</vUnCom>
        <vProd>4285.72</vProd>
        <cEANTrib>SEM GTIN</cEANTrib>
        <uTrib>UN</uTrib>
        <qTrib>4.0000</qTrib>
        <vUnTrib>1071.4300</vUnTrib>
        <indTot>1</indTot>
      </prod>
      <imposto>
        <ICMS>
          <ICMSSN101>
            <orig>0</orig>
            <CSOSN>101</CSOSN>
            <pCredSN>2.56</pCredSN>
            <vCredICMSSN>109.71</vCredICMSSN>
          </ICMSSN101>
        </ICMS>
        <IPI>
          <cEnq>999</cEnq>
          <IPITrib>
            <CST>99</CST>
            <vBC>4285.72</vBC>
            <pIPI>0.0000</pIPI>
            <vIPI>0.00</vIPI>
          </IPITrib>
        </IPI>
        <PIS>
          <PISOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pPIS>0.0000</pPIS>
            <vPIS>0.00</vPIS>
          </PISOutr>
        </PIS>
        <COFINS>
          <COFINSOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pCOFINS>0.0000</pCOFINS>
            <vCOFINS>0.00</vCOFINS>
          </COFINSOutr>
        </COFINS>
      </imposto>
    </det>
    <det nItem="3">
      <prod>
        <cProd>CAT-3L</cProd>
        <cEAN>SEM GTIN</cEAN>
        <xProd>CATALISADOR 3 LTS</xProd>
        <NCM>32089010</NCM>
        <CFOP>5118</CFOP>
        <uCom>UN</uCom>
        <qCom>14.0000</qCom>
        <vUnCom>357.1400</vUnCom>
        <vProd>4999.96</vProd>
        <cEANTrib>SEM GTIN</cEANTrib>
        <uTrib>UN</uTrib>
        <qTrib>14.0000</qTrib>
        <vUnTrib>357.1400</vUnTrib>
        <indTot>1</indTot>
      </prod>
      <imposto>
        <ICMS>
          <ICMSSN101>
            <orig>0</orig>
            <CSOSN>101</CSOSN>
            <pCredSN>2.56</pCredSN>
            <vCredICMSSN>128.00</vCredICMSSN>
          </ICMSSN101>
        </ICMS>
        <IPI>
          <cEnq>999</cEnq>
          <IPITrib>
            <CST>99</CST>
            <vBC>4999.96</vBC>
            <pIPI>0.0000</pIPI>
            <vIPI>0.00</vIPI>
          </IPITrib>
        </IPI>
        <PIS>
          <PISOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pPIS>0.0000</pPIS>
            <vPIS>0.00</vPIS>
          </PISOutr>
        </PIS>
        <COFINS>
          <COFINSOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pCOFINS>0.0000</pCOFINS>
            <vCOFINS>0.00</vCOFINS>
          </COFINSOutr>
        </COFINS>
      </imposto>
    </det>
    <total>
      <ICMSTot>
        <vBC>0.00</vBC>
        <vICMS>0.00</vICMS>
        <vICMSDeson>0.00</vICMSDeson>
        <vFCP>0.00</vFCP>
        <vBCST>0.00</vBCST>
        <vST>0.00</vST>
        <vFCPST>0.00</vFCPST>
        <vFCPSTRet>0.00</vFCPSTRet>
        <vProd>19999.98</vProd>
        <vFrete>0.00</vFrete>
        <vSeg>0.00</vSeg>
        <vDesc>0.00</vDesc>
        <vII>0.00</vII>
        <vIPI>0.00</vIPI>
        <vIPIDevol>0.00</vIPIDevol>
        <vPIS>0.00</vPIS>
        <vCOFINS>0.00</vCOFINS>
        <vOutro>0.00</vOutro>
        <vNF>19999.98</vNF>
      </ICMSTot>
    </total>
    <transp>
      <modFrete>0</modFrete>
    </transp>
    <pag>
      <detPag>
        <indPag>0</indPag>
        <tPag>01</tPag>
        <vPag>19999.98</vPag>
      </detPag>
    </pag>
    <infAdic>
      <infCpl>DOCUMENTO EMITIDO POR ME OU EPP OPTANTE PELO SIMPLES NACIONAL NAO GERA DIREITO A CREDITO FISCAL DE ISS E IPI. CONF ART 313 RICMS
VENDA A ORDEM - MERCADORIA A SER ENTREGUE NO ENDERECO: RUA DOUTOR LEOBERTO LEAL, 191 - FUNDOS - BAIRRO TAPAJOS - INDAIAL/SC - CEP 89080-166
REMESSA POR CONTA E ORDEM ATRAVES DA NF No. 4005 DE 25/09/2025
VENDA DE TINTAS EPOXI CINZA CLARO, AZUL E CATALISADORES
PAGAMENTO: A VISTA
FRETE: CIF - POR CONTA DO EMITENTE</infCpl>
    </infAdic>
  </infNFe>
</NFe>
```

---

## SEGUNDA NOTA: REMESSA POR CONTA E ORDEM (CFOP 6923)

### Especificações Obrigatórias:

#### 1. CONFIGURAÇÕES IDE (Identificação)
- **natOp:** "Remessa por conta e ordem de terceiros"
- **CFOP:** 6923
- **idDest:** 2 (operação interestadual - SP para SC)
- **finNFe:** 2 (NFe complementar)
- **indFinal:** 1 (É consumidor final)
- **indPres:** 9 (operação não presencial, outros)
- **indIntermed:** 0 (sem intermediador)
- **NFref:** OBRIGATÓRIO - referenciar a NFe de venda

#### 2. DESTINATÁRIO
- Usar dados do LOCAL DE ENTREGA (não o cliente comprador)
- Manter CNPJ do cliente mas endereço de entrega
- **indIEDest:** 9 (não contribuinte)
- NÃO incluir IE

#### 3. TRIBUTAÇÃO (Simples Nacional)
- **ICMSSN102** - Sem permissão de crédito
- **CSOSN:** 102
- Sem valores de crédito

#### 4. TRANSPORTADORA
- **CNPJ:** 03629957000602
- **Nome:** TRANSLIGUE TRANSP SERVICOS LTDA
- **IE:** 116338930114
- **modFrete:** 0 (CIF - por conta do emitente)

#### 5. INFORMAÇÕES ADICIONAIS OBRIGATÓRIAS
```
REMESSA POR CONTA E ORDEM DO ADQUIRENTE ORIGINAL, CONFORME NOTA FISCAL No. [NÚMERO DA VENDA]
E SERIE: 1, EMITIDA POR: [NOME EMITENTE] EM DATA: [DATA]
PRODUTO ENTREGUE DIRETAMENTE EM NOME DO CLIENTE FINAL: [DESTINATÁRIO FINAL]
AS MERCADORIAS RELACIONADAS ESTAO SENDO ENTREGUES POR CONTA E ORDEM DO
ESTABELECIMENTO ADQUIRENTE ORIGINAL:
CNPJ/MF: [CNPJ CLIENTE]
IE: [IE CLIENTE]
RAZAO SOCIAL: [NOME CLIENTE]
ENDERECO: [ENDEREÇO CLIENTE]
PROTOCOLO DE AUTORIZACAO DA NF DE VENDA: [PROTOCOLO]
CHAVE DE ACESSO DA NF DE VENDA: [CHAVE]
```

### XML COMPLETO APROVADO - NFe 4005 (PRODUÇÃO)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
  <infNFe Id="NFe35250914674829000184550010000040051198584542" versao="4.00">
    <ide>
      <cUF>35</cUF>
      <cNF>19858454</cNF>
      <natOp>Remessa por conta e ordem de terceiros</natOp>
      <mod>55</mod>
      <serie>1</serie>
      <nNF>4005</nNF>
      <dhEmi>2025-09-25T11:47:00-03:00</dhEmi>
      <dhSaiEnt>2025-09-25T14:00:00-03:00</dhSaiEnt>
      <tpNF>1</tpNF>
      <idDest>2</idDest>
      <cMunFG>3550308</cMunFG>
      <tpImp>1</tpImp>
      <tpEmis>1</tpEmis>
      <cDV>2</cDV>
      <tpAmb>1</tpAmb>
      <finNFe>2</finNFe>
      <indFinal>1</indFinal>
      <indPres>9</indPres>
      <indIntermed>0</indIntermed>
      <procEmi>0</procEmi>
      <verProc>1.0</verProc>
      <NFref>
        <refNFe>35250914674829000184550010000040031198584548</refNFe>
      </NFref>
    </ide>
    <emit>
      <CNPJ>14674829000184</CNPJ>
      <xNome>MP COMERCIO DE TINTAS EPOXI LTDA</xNome>
      <xFant>A CASA DO EPOXI</xFant>
      <enderEmit>
        <xLgr>Rua Siqueira Bueno</xLgr>
        <nro>1326</nro>
        <xBairro>Mooca</xBairro>
        <cMun>3550308</cMun>
        <xMun>São Paulo</xMun>
        <UF>SP</UF>
        <CEP>03173010</CEP>
        <cPais>1058</cPais>
        <xPais>BRASIL</xPais>
      </enderEmit>
      <IE>118563285111</IE>
      <CRT>1</CRT>
    </emit>
    <dest>
      <CNPJ>13537193000166</CNPJ>
      <xNome>208 EDERSON WILLIAN TEIXEIRA LTDA</xNome>
      <enderDest>
        <xLgr>RUA DOUTOR LEOBERTO LEAL</xLgr>
        <nro>191</nro>
        <xCpl>FUNDOS</xCpl>
        <xBairro>TAPAJOS</xBairro>
        <cMun>4208302</cMun>
        <xMun>INDAIAL</xMun>
        <UF>SC</UF>
        <CEP>89080166</CEP>
        <cPais>1058</cPais>
        <xPais>BRASIL</xPais>
        <fone>1197383680</fone>
      </enderDest>
      <indIEDest>9</indIEDest>
      <email>comercial@dmbconstrutora.com.br</email>
    </dest>
    <det nItem="1">
      <prod>
        <cProd>RAL7035-15L</cProd>
        <cEAN>SEM GTIN</cEAN>
        <xProd>TINTA EPOXI DUPLA FUNCAO 15L CINZA CLARO</xProd>
        <NCM>32089010</NCM>
        <CFOP>6923</CFOP>
        <uCom>UN</uCom>
        <qCom>10.0000</qCom>
        <vUnCom>1071.4300</vUnCom>
        <vProd>10714.30</vProd>
        <cEANTrib>SEM GTIN</cEANTrib>
        <uTrib>UN</uTrib>
        <qTrib>10.0000</qTrib>
        <vUnTrib>1071.4300</vUnTrib>
        <indTot>1</indTot>
      </prod>
      <imposto>
        <ICMS>
          <ICMSSN102>
            <orig>0</orig>
            <CSOSN>102</CSOSN>
          </ICMSSN102>
        </ICMS>
        <IPI>
          <cEnq>999</cEnq>
          <IPITrib>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pIPI>0.0000</pIPI>
            <vIPI>0.00</vIPI>
          </IPITrib>
        </IPI>
        <PIS>
          <PISOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pPIS>0.0000</pPIS>
            <vPIS>0.00</vPIS>
          </PISOutr>
        </PIS>
        <COFINS>
          <COFINSOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pCOFINS>0.0000</pCOFINS>
            <vCOFINS>0.00</vCOFINS>
          </COFINSOutr>
        </COFINS>
      </imposto>
    </det>
    <det nItem="2">
      <prod>
        <cProd>RAL5012-15L</cProd>
        <cEAN>SEM GTIN</cEAN>
        <xProd>TINTA EPOXI DUPLA FUNCAO 15L AZUL</xProd>
        <NCM>32089010</NCM>
        <CFOP>6923</CFOP>
        <uCom>UN</uCom>
        <qCom>4.0000</qCom>
        <vUnCom>1071.4300</vUnCom>
        <vProd>4285.72</vProd>
        <cEANTrib>SEM GTIN</cEANTrib>
        <uTrib>UN</uTrib>
        <qTrib>4.0000</qTrib>
        <vUnTrib>1071.4300</vUnTrib>
        <indTot>1</indTot>
      </prod>
      <imposto>
        <ICMS>
          <ICMSSN102>
            <orig>0</orig>
            <CSOSN>102</CSOSN>
          </ICMSSN102>
        </ICMS>
        <IPI>
          <cEnq>999</cEnq>
          <IPITrib>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pIPI>0.0000</pIPI>
            <vIPI>0.00</vIPI>
          </IPITrib>
        </IPI>
        <PIS>
          <PISOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pPIS>0.0000</pPIS>
            <vPIS>0.00</vPIS>
          </PISOutr>
        </PIS>
        <COFINS>
          <COFINSOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pCOFINS>0.0000</pCOFINS>
            <vCOFINS>0.00</vCOFINS>
          </COFINSOutr>
        </COFINS>
      </imposto>
    </det>
    <det nItem="3">
      <prod>
        <cProd>CAT-3L</cProd>
        <cEAN>SEM GTIN</cEAN>
        <xProd>CATALISADOR 3 LTS</xProd>
        <NCM>32089010</NCM>
        <CFOP>6923</CFOP>
        <uCom>UN</uCom>
        <qCom>14.0000</qCom>
        <vUnCom>357.1400</vUnCom>
        <vProd>4999.96</vProd>
        <cEANTrib>SEM GTIN</cEANTrib>
        <uTrib>UN</uTrib>
        <qTrib>14.0000</qTrib>
        <vUnTrib>357.1400</vUnTrib>
        <indTot>1</indTot>
      </prod>
      <imposto>
        <ICMS>
          <ICMSSN102>
            <orig>0</orig>
            <CSOSN>102</CSOSN>
          </ICMSSN102>
        </ICMS>
        <IPI>
          <cEnq>999</cEnq>
          <IPITrib>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pIPI>0.0000</pIPI>
            <vIPI>0.00</vIPI>
          </IPITrib>
        </IPI>
        <PIS>
          <PISOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pPIS>0.0000</pPIS>
            <vPIS>0.00</vPIS>
          </PISOutr>
        </PIS>
        <COFINS>
          <COFINSOutr>
            <CST>99</CST>
            <vBC>0.00</vBC>
            <pCOFINS>0.0000</pCOFINS>
            <vCOFINS>0.00</vCOFINS>
          </COFINSOutr>
        </COFINS>
      </imposto>
    </det>
    <total>
      <ICMSTot>
        <vBC>0.00</vBC>
        <vICMS>0.00</vICMS>
        <vICMSDeson>0.00</vICMSDeson>
        <vFCP>0.00</vFCP>
        <vBCST>0.00</vBCST>
        <vST>0.00</vST>
        <vFCPST>0.00</vFCPST>
        <vFCPSTRet>0.00</vFCPSTRet>
        <vProd>19999.98</vProd>
        <vFrete>0.00</vFrete>
        <vSeg>0.00</vSeg>
        <vDesc>0.00</vDesc>
        <vII>0.00</vII>
        <vIPI>0.00</vIPI>
        <vIPIDevol>0.00</vIPIDevol>
        <vPIS>0.00</vPIS>
        <vCOFINS>0.00</vCOFINS>
        <vOutro>0.00</vOutro>
        <vNF>19999.98</vNF>
      </ICMSTot>
    </total>
    <transp>
      <modFrete>0</modFrete>
      <transporta>
        <CNPJ>03629957000602</CNPJ>
        <xNome>TRANSLIGUE TRANSP SERVICOS LTDA</xNome>
        <IE>116338930114</IE>
        <xEnder>R. Domingos Pacheco, 179, Qd 4, Box 11</xEnder>
        <xMun>São Paulo</xMun>
        <UF>SP</UF>
      </transporta>
      <vol>
        <qVol>28</qVol>
        <esp>BALDE/GALAO</esp>
        <marca>MP TINTAS</marca>
        <pesoL>420.000</pesoL>
        <pesoB>444.000</pesoB>
      </vol>
    </transp>
    <cobr>
      <fat>
        <nFat>4003</nFat>
        <vOrig>19999.98</vOrig>
        <vLiq>19999.98</vLiq>
      </fat>
    </cobr>
    <pag>
      <detPag>
        <indPag>0</indPag>
        <tPag>90</tPag>
        <vPag>0.00</vPag>
      </detPag>
    </pag>
    <infAdic>
      <infCpl>DOCUMENTO EMITIDO POR ME OU EPP OPTANTE PELO SIMPLES NACIONAL NAO GERA DIREITO A CREDITO FISCAL DE ISS E IPI. CONF ART 313 RICMS
REMESSA POR CONTA E ORDEM DO ADQUIRENTE ORIGINAL, CONFORME NOTA FISCAL No. 4003 E SERIE: 1, EMITIDA POR: MP COMERCIO DE TINTAS EPOXI LTDA EM DATA: 25/09/2025
PRODUTO ENTREGUE DIRETAMENTE EM NOME DO CLIENTE FINAL: SECRETARIA MUNICIPAL DE EDUCACAO DE INDAIAL
AS MERCADORIAS RELACIONADAS ESTAO SENDO ENTREGUES POR CONTA E ORDEM DO ESTABELECIMENTO ADQUIRENTE ORIGINAL:
CNPJ/MF: 13.537.193/0001-66
IE: 509008870117
RAZAO SOCIAL: 208 EDERSON WILLIAN TEIXEIRA LTDA
ENDERECO: RUA RIO DE JANEIRO, 870 - FUNDOS - CENTRO - PARAPUA/SP
PROTOCOLO DE AUTORIZACAO DA NF DE VENDA: 135252828843945
CHAVE DE ACESSO DA NF DE VENDA: 35250914674829000184550010000040031198584548
OPERACAO DE REMESSA POR CONTA E ORDEM - SEM DESTAQUE DE ICMS
LOCAL DE ENTREGA: RUA DOUTOR LEOBERTO LEAL, 191 - FUNDOS - TAPAJOS - INDAIAL/SC - CEP 89080-166
OBRA/DESTINATARIO FINAL: SECRETARIA MUNICIPAL DE EDUCACAO DE INDAIAL
TRANSPORTADORA: TRANSLIGUE - CNPJ: 03.629.957/0006-02</infCpl>
    </infAdic>
  </infNFe>
</NFe>
```

---

## SEQUÊNCIA DE EMISSÃO OBRIGATÓRIA

### PASSO 1: EMITIR NFe DE VENDA (5118)
1. Configurar XML com dados do cliente comprador
2. CFOP 5118, idDest=1, indFinal=0
3. CSOSN 101 com crédito
4. Enviar ao SEFAZ com processamento SÍNCRONO
5. Aguardar protocolo de autorização
6. Salvar chave de acesso e protocolo

### PASSO 2: EMITIR NFe DE REMESSA (6923)
1. Configurar XML com endereço de entrega
2. CFOP 6923, idDest=2, indFinal=1
3. CSOSN 102 sem crédito
4. **OBRIGATÓRIO:** Referenciar NFe de venda no campo NFref
5. Incluir transportadora com CNPJ correto
6. Adicionar todas as informações nas observações
7. Enviar ao SEFAZ com processamento SÍNCRONO
8. Aguardar protocolo de autorização

---

## PONTOS DE ATENÇÃO CRÍTICOS

### ERROS QUE OCORRERAM EM PRODUÇÃO (mesmo após homologação OK):

1. **DV da Chave (erro 253):**
   - Recalcular sempre usando módulo 11
   - Usar script `recalcular_chave.php`

2. **Processamento Assíncrono (erro 452):**
   - SEMPRE usar parâmetro 1 (síncrono) para SEFAZ-SP
   - `$tools->sefazEnviaLote([$xmlAssinado], $idLote, 1);`

3. **Indicador de Intermediador (erro 434):**
   - SEMPRE incluir `<indIntermed>0</indIntermed>`
   - Mesmo que não tenha intermediador

4. **CSOSN Incompatível (erro 600):**
   - Venda (5118): CSOSN 101
   - Remessa (6923): CSOSN 102 (não 101!)

5. **NFe Referenciada (erro 254):**
   - NFe de remessa DEVE referenciar a venda
   - Incluir tag NFref com chave completa

6. **Transportadora (erro 542):**
   - Verificar CNPJ correto: 03629957000602
   - Incluir IE: 116338930114

---

## CONFIGURAÇÕES PHP NECESSÁRIAS

```php
// Configuração SEFAZ-SP
$configJson = json_encode([
    'tpAmb' => 1, // PRODUÇÃO
    'razaosocial' => 'MP COMERCIO DE TINTAS EPOXI LTDA',
    'siglaUF' => 'SP',
    'cnpj' => '14674829000184',
    'schemes' => 'PL_009_V4',
    'versao' => '4.00'
]);

// Certificado Digital
$pfxContent = file_get_contents('MP_COMERCIO_AES.pfx');
$certificate = Certificate::readPfx($pfxContent, 'Mar180123');

// IMPORTANTE: Processamento SÍNCRONO
$resp = $tools->sefazEnviaLote([$xmlAssinado], $idLote, 1);
```

---

## VALIDAÇÕES ANTES DO ENVIO

### Para NFe de Venda (5118):
- [ ] Cliente tem CNPJ e IE válidos em SP
- [ ] Endereço de entrega está nas observações
- [ ] CSOSN = 101
- [ ] indFinal = 0
- [ ] idDest = 1

### Para NFe de Remessa (6923):
- [ ] NFref preenchida com chave da venda
- [ ] Protocolo da venda nas observações
- [ ] Endereço de destino no campo dest
- [ ] CSOSN = 102
- [ ] indFinal = 1
- [ ] idDest = 2
- [ ] indIEDest = 9
- [ ] Transportadora com CNPJ correto

---

## RESULTADO ESPERADO

- **NFe Venda:** Protocolo autorizado (ex: 135252828843945)
- **NFe Remessa:** Protocolo autorizado (ex: 135252829135688)
- **Status SEFAZ:** cStat = 100 (Autorizado)
- **DANFEs:** 2 PDFs para impressão e envio

---

*Este modelo está baseado em operação real autorizada pelo SEFAZ-SP em 25/09/2025*
*XMLs incluídos são os exatos que foram aprovados em produção*