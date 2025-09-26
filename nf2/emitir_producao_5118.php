<?php

/**
 * EMISSÃO NFE REAL - AMBIENTE DE PRODUÇÃO
 * NFe 4003 - CFOP 5118 - Venda à ordem
 * Valor: R$ 19.999,98
 */

require_once "vendor/autoload.php";

use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;
use NFePHP\NFe\Common\Standardize;
use NFePHP\NFe\Complements;

echo "🚨 EMISSÃO EM PRODUÇÃO REAL - NFe 4003 🚨\n";
echo "=========================================\n\n";

try {
    // 1. CONFIGURAÇÕES PARA PRODUÇÃO
    $configJson = json_encode([
        'atualizacao' => date('Y-m-d H:i:s'),
        'tpAmb' => 1, // PRODUÇÃO REAL
        'razaosocial' => 'MP COMERCIO DE TINTAS EPOXI LTDA',
        'siglaUF' => 'SP',
        'cnpj' => '14674829000184',
        'schemes' => 'PL_009_V4',
        'versao' => '4.00',
        'tokenIBPT' => '',
        'CSC' => '',
        'CSCid' => '',
        'proxyConf' => [
            'proxyIp' => '',
            'proxyPort' => '',
            'proxyUser' => '',
            'proxyPass' => ''
        ]
    ]);

    // 2. CERTIFICADO DIGITAL
    echo "1️⃣ Carregando certificado digital...\n";
    $pfxContent = file_get_contents('MP_COMERCIO_AES.pfx');
    $certificate = Certificate::readPfx($pfxContent, 'Mar180123');
    echo "   ✅ Certificado carregado\n\n";

    // 3. CRIAR OBJETO TOOLS
    $tools = new Tools($configJson, $certificate);
    $tools->model('55');

    // 4. TESTAR STATUS SEFAZ PRODUÇÃO
    echo "2️⃣ Verificando status SEFAZ-SP PRODUÇÃO...\n";
    $statusResponse = $tools->sefazStatus();
    $st = new Standardize();
    $stdStatus = $st->toStd($statusResponse);

    if ($stdStatus->cStat == 107) {
        echo "   ✅ SEFAZ-SP PRODUÇÃO ONLINE\n\n";
    } else {
        throw new Exception("SEFAZ-SP indisponível: {$stdStatus->xMotivo}");
    }

    // 5. LER XML PARA PRODUÇÃO
    echo "3️⃣ Carregando XML de produção...\n";
    $xml = file_get_contents('NF_PRODUCAO_5118.xml');

    // Verificar ambiente
    if (strpos($xml, '<tpAmb>1</tpAmb>') === false) {
        throw new Exception("XML não está configurado para PRODUÇÃO!");
    }
    echo "   ✅ XML de produção carregado\n\n";

    // 6. ASSINAR XML
    echo "4️⃣ Assinando XML digitalmente...\n";
    $xmlAssinado = $tools->signNFe($xml);
    file_put_contents('NF_PRODUCAO_5118_assinado.xml', $xmlAssinado);
    echo "   ✅ XML assinado\n\n";

    // 7. ÚLTIMA CONFIRMAÇÃO
    echo "⚠️  ÚLTIMA CONFIRMAÇÃO ANTES DO ENVIO REAL ⚠️\n";
    echo "==============================================\n";
    echo "NFe: 4003\n";
    echo "Cliente: 208 EDERSON WILLIAN TEIXEIRA LTDA\n";
    echo "Valor: R$ 19.999,98\n";
    echo "Entrega: Indaial/SC\n";
    echo "AMBIENTE: PRODUÇÃO REAL\n\n";
    echo "Digite 'ENVIAR' para confirmar: ";

    $confirmacao = trim(fgets(STDIN));

    if ($confirmacao !== 'ENVIAR') {
        echo "\n❌ Emissão cancelada pelo usuário.\n";
        exit;
    }

    // 8. ENVIAR AO SEFAZ - PROCESSAMENTO SÍNCRONO
    echo "\n5️⃣ ENVIANDO NFe REAL AO SEFAZ-SP...\n";
    $idLote = str_pad(rand(1, 999999999999999), 15, '0', STR_PAD_LEFT);
    $resp = $tools->sefazEnviaLote([$xmlAssinado], $idLote, 1); // 1 = síncrono

    // Salvar resposta
    file_put_contents('resposta_PRODUCAO_4003.xml', $resp);
    echo "   ✅ Resposta recebida\n\n";

    // 9. PROCESSAR RESPOSTA
    $std = $st->toStd($resp);

    if ($std->cStat == 104) {
        // Lote processado
        if (isset($std->protNFe)) {
            $protNFe = $std->protNFe;
            echo "📊 RESULTADO DA EMISSÃO REAL:\n";
            echo "==============================\n";
            echo "Chave: {$protNFe->infProt->chNFe}\n";
            echo "Status: {$protNFe->infProt->cStat}\n";
            echo "Motivo: {$protNFe->infProt->xMotivo}\n\n";

            if ($protNFe->infProt->cStat == 100) {
                echo "🎉 NFE REAL AUTORIZADA COM SUCESSO! 🎉\n";
                echo "=====================================\n";
                echo "✅ Protocolo: {$protNFe->infProt->nProt}\n";
                echo "✅ Data/Hora: {$protNFe->infProt->dhRecbto}\n";
                echo "✅ Valor: R$ 19.999,98\n";
                echo "✅ NFe: 4003\n\n";

                // Criar XML protocolado
                $xmlProtocolado = Complements::toAuthorize($xmlAssinado, $resp);
                file_put_contents('NFe_4003_PRODUCAO_autorizada.xml', $xmlProtocolado);

                // Gerar DANFE
                echo "6️⃣ Gerando DANFE oficial...\n";
                $danfe = new \NFePHP\DA\NFe\Danfe($xmlProtocolado);
                $pdf = $danfe->render();
                file_put_contents('DANFE_4003_PRODUCAO_OFICIAL.pdf', $pdf);

                echo "   ✅ DANFE gerada: DANFE_4003_PRODUCAO_OFICIAL.pdf\n\n";
                echo "🏁 EMISSÃO CONCLUÍDA COM SUCESSO!\n";
                echo "==================================\n";
                echo "NFe válida com valor fiscal legal.\n";
                echo "Pode ser consultada em:\n";
                echo "http://www.nfe.fazenda.gov.br/portal/consultaRecaptcha.aspx\n";

            } else {
                echo "❌ NFE REJEITADA PELO SEFAZ\n";
                echo "Verifique o motivo e tente novamente.\n";
            }
        }
    } else {
        echo "❌ Erro no envio: {$std->cStat} - {$std->xMotivo}\n";
    }

} catch (\Exception $e) {
    echo "\n❌ ERRO: " . $e->getMessage() . "\n";
    echo "A emissão foi interrompida.\n";
}