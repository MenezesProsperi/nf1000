<?php

/**
 * CARTA DE CORREÇÃO ELETRÔNICA - CCe
 * Correção do peso na NFe 4005 (Remessa)
 *
 * ERRO: Peso informado incorretamente
 * CORREÇÃO: Peso correto é 294 kg (14 baldes de 18kg + 14 galões de 3kg)
 */

require_once "vendor/autoload.php";

use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;
use NFePHP\NFe\Common\Standardize;
use NFePHP\NFe\Complements;

echo "📝 CARTA DE CORREÇÃO ELETRÔNICA - NFe 4005\n";
echo "==========================================\n\n";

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

    // 4. DADOS DA CARTA DE CORREÇÃO
    echo "2️⃣ Dados da Carta de Correção:\n";
    echo "   📋 NFe: 4005 - Remessa\n";
    echo "   🔑 Chave: 35250914674829000184550010000040051198584542\n";
    echo "   ❌ Erro: Peso informado 420kg/444kg\n";
    echo "   ✅ Correção: Peso correto 294kg\n\n";

    // Chave da NFe que será corrigida
    $chave = '35250914674829000184550010000040051198584542';

    // Texto da correção (máximo 1000 caracteres)
    $xCorrecao = "CORREÇÃO DO PESO DOS VOLUMES: ";
    $xCorrecao .= "Onde consta PESO LÍQUIDO: 420.000 kg e PESO BRUTO: 444.000 kg, ";
    $xCorrecao .= "leia-se PESO LÍQUIDO: 294.000 kg e PESO BRUTO: 294.000 kg. ";
    $xCorrecao .= "Peso correto calculado: 14 baldes de 18kg (252kg) + 14 galões de 3kg (42kg) = 294kg total.";

    // Número sequencial do evento (primeira correção = 1)
    $nSeqEvento = 1;

    echo "3️⃣ Texto da correção:\n";
    echo wordwrap($xCorrecao, 70, "\n   ");
    echo "\n\n";

    // 5. CONFIRMAÇÃO
    echo "⚠️  CONFIRMAÇÃO PARA ENVIO DA CARTA DE CORREÇÃO ⚠️\n";
    echo "===================================================\n";
    echo "NFe: 4005 (REMESSA)\n";
    echo "Protocolo NFe: 135252829135688\n";
    echo "Correção: PESO DE 420/444 kg PARA 294/294 kg\n";
    echo "AMBIENTE: PRODUÇÃO REAL\n\n";
    echo "Digite 'ENVIAR CCE' para confirmar: ";

    $confirmacao = trim(fgets(STDIN));

    if ($confirmacao !== 'ENVIAR CCE') {
        echo "\n❌ Envio cancelado pelo usuário.\n";
        exit;
    }

    // 6. ENVIAR CARTA DE CORREÇÃO
    echo "\n4️⃣ ENVIANDO CARTA DE CORREÇÃO AO SEFAZ...\n";
    $response = $tools->sefazCCe($chave, $xCorrecao, $nSeqEvento);

    // Salvar resposta
    file_put_contents('resposta_CCe_NFe_4005.xml', $response);
    echo "   ✅ Resposta recebida\n\n";

    // 7. PROCESSAR RESPOSTA
    $st = new Standardize();
    $std = $st->toStd($response);

    echo "5️⃣ RESULTADO DO ENVIO:\n";
    echo "====================\n";

    // Verificar se o lote foi processado
    if ($std->cStat != 128) {
        // Erro no processamento do lote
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
                echo "\n🎉 CARTA DE CORREÇÃO REGISTRADA COM SUCESSO! 🎉\n";
                echo "==============================================\n";
                echo "✅ Protocolo: {$infEvento->nProt}\n";
                echo "✅ Data/Hora: {$infEvento->dhRegEvento}\n";
                echo "✅ Evento: {$infEvento->xEvento}\n";
                echo "✅ NFe corrigida: 4005\n\n";

                // Protocolar a carta de correção
                echo "6️⃣ Protocolando Carta de Correção...\n";
                $xmlProtocolado = Complements::toAuthorize($tools->lastRequest, $response);

                // Salvar XML protocolado
                $nomeArquivo = "CCe_NFe_4005_protocolo_{$infEvento->nProt}.xml";
                file_put_contents($nomeArquivo, $xmlProtocolado);

                echo "   ✅ XML protocolado salvo: {$nomeArquivo}\n\n";

                echo "📝 INSTRUÇÕES IMPORTANTES:\n";
                echo "1. A Carta de Correção foi registrada no SEFAZ\n";
                echo "2. Guarde o arquivo XML protocolado\n";
                echo "3. Envie cópia para o destinatário e transportadora\n";
                echo "4. O peso correto agora consta como 294 kg\n";

            } elseif ($cStat == '573') {
                echo "\n⚠️ Já existe uma Carta de Correção para esta NFe\n";
                echo "Para fazer nova correção, incremente nSeqEvento\n";
            } else {
                echo "\n❌ CARTA DE CORREÇÃO REJEITADA\n";
                echo "Verifique o motivo e tente novamente\n";
            }
        }
    }

} catch (\Exception $e) {
    echo "\n❌ ERRO: " . $e->getMessage() . "\n";
    echo "A carta de correção não foi enviada.\n";
}

echo "\n";