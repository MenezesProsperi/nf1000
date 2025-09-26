# GUIA COMPLETO - CARTA DE CORREÇÃO ELETRÔNICA (CC-e)

## O QUE É CARTA DE CORREÇÃO

A Carta de Correção Eletrônica (CC-e) é um evento oficial para corrigir erros em NFe já autorizada pelo SEFAZ, prevista no Ajuste SINIEF 07/05.

**Tipo de Evento:** 110110
**Processo:** Síncrono
**Limite:** Até 20 correções por NFe

---

## QUANDO USAR CARTA DE CORREÇÃO

### ✅ PODE SER CORRIGIDO:
- Peso dos volumes
- Quantidade de volumes
- Especificação/espécie dos volumes
- Marca dos volumes
- Numeração dos volumes
- Informações adicionais/complementares
- Dados do transportador (exceto CNPJ)
- Modal de frete
- Endereço de entrega (informações complementares)
- Correção de digitação em descrição de produtos
- Código de produto interno
- NCM (em alguns casos específicos)

### ❌ NÃO PODE SER CORRIGIDO:
- **Valores que afetam impostos:**
  - Base de cálculo
  - Alíquota
  - Valor do produto
  - Quantidade do produto
  - Valor total da nota
  - Valores de ICMS, IPI, PIS, COFINS

- **Dados cadastrais principais:**
  - CNPJ/CPF do emitente
  - CNPJ/CPF do destinatário
  - Razão social (mudança de empresa)
  - Inscrição Estadual

- **Dados fundamentais:**
  - Data de emissão
  - Data de saída
  - CFOP
  - Natureza da operação (em casos que alteram tributação)

---

## EXEMPLO REAL: CORREÇÃO DE PESO

### Caso Prático - NFe 4005
**Erro:** Peso dos volumes informado incorretamente
**NFe Original:**
- Peso Líquido: 420 kg
- Peso Bruto: 444 kg

**Correção:**
- Peso Líquido: 294 kg
- Peso Bruto: 294 kg

**Justificativa:** 14 baldes de 18kg (252kg) + 14 galões de 3kg (42kg) = 294kg

---

## PROCEDIMENTO PASSO A PASSO

### PASSO 1: IDENTIFICAR O ERRO
```php
// Dados necessários
$chaveNFe = '35250914674829000184550010000040051198584542'; // 44 dígitos
$protocoloNFe = '135252829135688'; // Protocolo da NFe autorizada
```

### PASSO 2: REDIGIR A CORREÇÃO
```php
// Texto da correção (máximo 1000 caracteres)
$xCorrecao = "CORREÇÃO DO PESO DOS VOLUMES: ";
$xCorrecao .= "Onde consta PESO LÍQUIDO: 420.000 kg e PESO BRUTO: 444.000 kg, ";
$xCorrecao .= "leia-se PESO LÍQUIDO: 294.000 kg e PESO BRUTO: 294.000 kg. ";
$xCorrecao .= "Peso correto calculado: 14 baldes de 18kg (252kg) + 14 galões de 3kg (42kg) = 294kg total.";
```

**Regras do texto:**
- Seja claro e específico
- Use "Onde consta X, leia-se Y"
- Explique o motivo se necessário
- Máximo 1000 caracteres

### PASSO 3: CONFIGURAR O AMBIENTE
```php
use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;
use NFePHP\NFe\Common\Standardize;
use NFePHP\NFe\Complements;

// Configuração
$configJson = json_encode([
    'tpAmb' => 1, // 1=Produção, 2=Homologação
    'razaosocial' => 'MP COMERCIO DE TINTAS EPOXI LTDA',
    'siglaUF' => 'SP',
    'cnpj' => '14674829000184',
    'schemes' => 'PL_009_V4',
    'versao' => '4.00'
]);

// Certificado
$certificate = Certificate::readPfx($pfxContent, 'senha');
$tools = new Tools($configJson, $certificate);
$tools->model('55');
```

### PASSO 4: ENVIAR A CARTA DE CORREÇÃO
```php
// Parâmetros do evento
$chave = '35250914674829000184550010000040051198584542';
$xCorrecao = 'Texto da correção...';
$nSeqEvento = 1; // 1 para primeira correção, 2 para segunda, etc.

// Enviar ao SEFAZ
$response = $tools->sefazCCe($chave, $xCorrecao, $nSeqEvento);
```

### PASSO 5: PROCESSAR A RESPOSTA
```php
$st = new Standardize();
$std = $st->toStd($response);

if ($std->cStat == 128) { // Lote processado
    $cStat = $std->retEvento->infEvento->cStat;

    if ($cStat == '135' || $cStat == '136') {
        // SUCESSO - Carta registrada
        $protocolo = $std->retEvento->infEvento->nProt;

        // Protocolar o XML
        $xmlProtocolado = Complements::toAuthorize($tools->lastRequest, $response);
        file_put_contents("CCe_protocolo_{$protocolo}.xml", $xmlProtocolado);
    }
}
```

---

## CÓDIGOS DE RETORNO

### SUCESSO
| cStat | Significado |
|-------|------------|
| 128 | Lote de Evento Processado |
| 135 | Evento registrado e vinculado a NF-e |
| 136 | Evento registrado, mas não vinculado a NF-e |

### ERROS COMUNS
| cStat | Erro | Solução |
|-------|------|---------|
| 573 | Duplicidade de Evento | Incrementar nSeqEvento |
| 574 | Autor diverge do emissor | Usar certificado correto |
| 580 | NFe não autorizada | NFe deve estar autorizada |
| 594 | Sequência maior que permitido | Máximo 20 correções |
| 784 | NFC-e não permite CC-e | Apenas para NFe modelo 55 |

---

## MÚLTIPLAS CORREÇÕES

### Importante sobre Sequência:
```php
// PRIMEIRA correção
$nSeqEvento = 1;
$xCorrecao = "Correção do peso...";

// SEGUNDA correção (DEVE incluir a primeira)
$nSeqEvento = 2;
$xCorrecao = "Correção do peso... E TAMBÉM correção do endereço...";

// TERCEIRA correção (DEVE incluir todas anteriores)
$nSeqEvento = 3;
$xCorrecao = "Todas as correções anteriores... E TAMBÉM nova correção...";
```

**⚠️ ATENÇÃO:** Cada nova CC-e SUBSTITUI a anterior, por isso deve conter TODAS as correções!

---

## SCRIPT COMPLETO EXEMPLO

```php
<?php
require_once "vendor/autoload.php";

use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;
use NFePHP\NFe\Common\Standardize;
use NFePHP\NFe\Complements;

try {
    // Configuração
    $configJson = json_encode([
        'tpAmb' => 1, // Produção
        'razaosocial' => 'SUA EMPRESA LTDA',
        'siglaUF' => 'SP',
        'cnpj' => '00000000000000',
        'schemes' => 'PL_009_V4',
        'versao' => '4.00'
    ]);

    // Certificado
    $pfxContent = file_get_contents('certificado.pfx');
    $certificate = Certificate::readPfx($pfxContent, 'senha');

    // Tools
    $tools = new Tools($configJson, $certificate);
    $tools->model('55');

    // Dados da correção
    $chave = 'CHAVE_DE_44_DIGITOS';
    $xCorrecao = 'TEXTO_DA_CORRECAO';
    $nSeqEvento = 1;

    // Enviar
    $response = $tools->sefazCCe($chave, $xCorrecao, $nSeqEvento);

    // Processar resposta
    $st = new Standardize();
    $std = $st->toStd($response);

    if ($std->cStat == 128) {
        $infEvento = $std->retEvento->infEvento;

        if ($infEvento->cStat == '135') {
            echo "✅ CC-e autorizada! Protocolo: {$infEvento->nProt}\n";

            // Protocolar
            $xml = Complements::toAuthorize($tools->lastRequest, $response);
            file_put_contents("CCe_{$infEvento->nProt}.xml", $xml);
        } else {
            echo "❌ Rejeitada: {$infEvento->xMotivo}\n";
        }
    }
} catch (Exception $e) {
    echo "Erro: " . $e->getMessage();
}
```

---

## CHECKLIST PARA EMISSÃO

### Antes de Enviar:
- [ ] NFe está autorizada (tem protocolo)
- [ ] Erro pode ser corrigido via CC-e
- [ ] Texto da correção está claro
- [ ] Certificado digital válido
- [ ] Ambiente correto (produção/homologação)
- [ ] nSeqEvento correto (1, 2, 3...)

### Após Enviar:
- [ ] Salvar XML protocolado
- [ ] Enviar cópia ao destinatário
- [ ] Enviar cópia ao transportador
- [ ] Arquivar junto com NFe
- [ ] Registrar na contabilidade

---

## RESULTADO ESPERADO

### XML de Retorno com Sucesso:
```xml
<retEvento versao="1.00">
    <infEvento>
        <tpAmb>1</tpAmb>
        <cOrgao>35</cOrgao>
        <cStat>135</cStat>
        <xMotivo>Evento registrado e vinculado a NF-e</xMotivo>
        <chNFe>35250914674829000184550010000040051198584542</chNFe>
        <tpEvento>110110</tpEvento>
        <xEvento>Carta de Correção registrada</xEvento>
        <nSeqEvento>1</nSeqEvento>
        <dhRegEvento>2025-09-25T12:58:57-03:00</dhRegEvento>
        <nProt>135252829896273</nProt>
    </infEvento>
</retEvento>
```

---

## OBSERVAÇÕES IMPORTANTES

1. **Prazo:** Não há prazo limite, mas recomenda-se corrigir o quanto antes
2. **Quantidade:** Máximo 20 correções por NFe
3. **Impressão:** CC-e não tem DANFE próprio
4. **Validade:** CC-e tem mesma validade jurídica da NFe
5. **Arquivo:** Manter XML protocolado por 5 anos
6. **Substituição:** Cada nova CC-e substitui a anterior

---

## CASO DE SUCESSO

**NFe 4005** - Remessa por conta e ordem
- **Erro:** Peso 420/444 kg
- **Correção:** Peso 294/294 kg
- **Protocolo CC-e:** 135252829896273
- **Data:** 25/09/2025 12:58:57
- **Status:** ✅ Autorizada e vinculada

---

*Documento baseado em operação real executada com sucesso no SEFAZ-SP*
*Última atualização: 25/09/2025*