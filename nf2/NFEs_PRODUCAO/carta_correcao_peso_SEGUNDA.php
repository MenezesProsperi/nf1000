<?php

/**
 * SEGUNDA CARTA DE CORREÇÃO - CORRIGIR PESO LÍQUIDO
 * NFe 4005 - Sequência 2
 *
 * CORREÇÃO ANTERIOR (seq 1): Peso líquido e bruto como 294kg (ERRO!)
 * CORREÇÃO NOVA (seq 2): Peso líquido 244kg, peso bruto 294kg (CORRETO!)
 */

require_once "vendor/autoload.php";

use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;
use NFePHP\NFe\Common\Standardize;
use NFePHP\NFe\Complements;

echo "📝 SEGUNDA CARTA DE CORREÇÃO - CORREÇÃO DO PESO LÍQUIDO\n";
echo "========================================================\n\n";

try {
    // 1. CONFIGURAÇÕES
    $configJson = json_encode([
        'atualizacao' => date('Y-m-d H:i:s'),
        'tpAmb' => 1, // PRODUÇÃO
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

    // 3. INICIALIZAR TOOLS
    $tools = new Tools($configJson, $certificate);
    $tools->model('55');

    // 4. DADOS DA SEGUNDA CORREÇÃO
    echo "2️⃣ SEGUNDA Carta de Correção:\n";
    echo "   📋 NFe: 4005 - Remessa\n";
    echo "   🔑 Chave: 35250914674829000184550010000040051198584542\n";
    echo "   ⚠️ Correção anterior tinha erro no peso líquido\n";
    echo "   ✅ Correção: Peso Líquido 244kg, Peso Bruto 294kg\n\n";

    // Chave da NFe
    $chave = '35250914674829000184550010000040051198584542';

    // IMPORTANTE: Segunda correção DEVE incluir TUDO (anterior + nova)
    $xCorrecao = "CORREÇÃO DO PESO DOS VOLUMES: ";
    $xCorrecao .= "Onde consta PESO LÍQUIDO: 420.000 kg e PESO BRUTO: 444.000 kg, ";
    $xCorrecao .= "leia-se PESO LÍQUIDO: 244.000 kg e PESO BRUTO: 294.000 kg. ";
    $xCorrecao .= "Cálculo correto: Peso bruto = 14 baldes (18kg cada) + 14 galões (3kg cada) = 294kg. ";
    $xCorrecao .= "Peso líquido = somente produtos sem embalagens = 244kg.";

    // SEQUÊNCIA 2 (segunda correção)
    $nSeqEvento = 2;

    echo "3️⃣ Texto da correção (inclui anterior):\n";
    echo wordwrap($xCorrecao, 70, "\n   ");
    echo "\n\n";

    // 5. CONFIRMAÇÃO
    echo "⚠️  CONFIRMAÇÃO PARA ENVIO DA SEGUNDA CARTA DE CORREÇÃO ⚠️\n";
    echo "===========================================================\n";
    echo "NFe: 4005 (REMESSA)\n";
    echo "Sequência: 2ª CORREÇÃO\n";
    echo "Correção: PESO LÍQUIDO 244kg / PESO BRUTO 294kg\n";
    echo "AMBIENTE: PRODUÇÃO REAL\n\n";
    echo "Digite 'ENVIAR SEGUNDA CCE' para confirmar: ";

    $confirmacao = trim(fgets(STDIN));

    if ($confirmacao !== 'ENVIAR SEGUNDA CCE') {
        echo "\n❌ Envio cancelado pelo usuário.\n";
        exit;
    }

    // 6. ENVIAR SEGUNDA CARTA DE CORREÇÃO
    echo "\n4️⃣ ENVIANDO SEGUNDA CARTA DE CORREÇÃO AO SEFAZ...\n";
    $response = $tools->sefazCCe($chave, $xCorrecao, $nSeqEvento);

    // Salvar resposta
    file_put_contents('resposta_CCe_SEGUNDA_NFe_4005.xml', $response);
    echo "   ✅ Resposta recebida\n\n";

    // 7. PROCESSAR RESPOSTA
    $st = new Standardize();
    $std = $st->toStd($response);

    echo "5️⃣ RESULTADO DO ENVIO:\n";
    echo "====================\n";

    // Verificar se o lote foi processado
    if ($std->cStat != 128) {
        echo "❌ ERRO NO PROCESSAMENTO DO LOTE\n";
        echo "Código: {$std->cStat}\n";
        echo "Motivo: {$std->xMotivo}\n";
    } else {
        echo "Lote processado com sucesso\n\n";

        // Verificar o evento específico
        if (isset($std->retEvento->infEvento)) {
            $infEvento = $std->retEvento->infEvento;
            $cStat = $infEvento->cStat;

            echo "📊 RESULTADO DO EVENTO:\n";
            echo "Status: {$cStat}\n";
            echo "Motivo: {$infEvento->xMotivo}\n";

            if ($cStat == '135' || $cStat == '136') {
                echo "\n🎉 SEGUNDA CARTA DE CORREÇÃO REGISTRADA! 🎉\n";
                echo "============================================\n";
                echo "✅ Protocolo: {$infEvento->nProt}\n";
                echo "✅ Data/Hora: {$infEvento->dhRegEvento}\n";
                echo "✅ Sequência: 2ª correção\n";
                echo "✅ NFe corrigida: 4005\n\n";

                echo "📋 VALORES CORRETOS AGORA:\n";
                echo "   Peso Líquido: 244 kg (somente produtos)\n";
                echo "   Peso Bruto: 294 kg (com embalagens)\n\n";

                // Protocolar a carta de correção
                echo "6️⃣ Protocolando Segunda Carta de Correção...\n";
                $xmlProtocolado = Complements::toAuthorize($tools->lastRequest, $response);

                // Salvar XML protocolado
                $nomeArquivo = "CCe_SEGUNDA_NFe_4005_protocolo_{$infEvento->nProt}.xml";
                file_put_contents($nomeArquivo, $xmlProtocolado);

                echo "   ✅ XML protocolado salvo: {$nomeArquivo}\n\n";

                echo "📝 IMPORTANTE:\n";
                echo "1. Esta segunda correção SUBSTITUI a anterior\n";
                echo "2. Envie esta nova correção para transportadora e cliente\n";
                echo "3. Os valores corretos agora são:\n";
                echo "   - Peso Líquido: 244 kg\n";
                echo "   - Peso Bruto: 294 kg\n";

            } else {
                echo "\n❌ CARTA DE CORREÇÃO REJEITADA\n";
                echo "Verifique o motivo e tente novamente\n";
            }
        }
    }

} catch (\Exception $e) {
    echo "\n❌ ERRO: " . $e->getMessage() . "\n";
}

echo "\n";