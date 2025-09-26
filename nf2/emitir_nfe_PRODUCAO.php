<?php

// 🚨 EMISSÃO NFe REAL - AMBIENTE DE PRODUÇÃO 🚨

require_once 'sped-nfe/vendor/autoload.php';
require_once 'dados_nfe.php';

use NFePHP\Common\Certificate;
use NFePHP\NFe\Tools;
use NFePHP\NFe\Common\Standardize;

echo "🚨 NFe REAL - AMBIENTE DE PRODUÇÃO 🚨\n";
echo "=====================================\n";

try {
    // 1. CARREGAR CERTIFICADO
    echo "1️⃣ Carregando certificado...\n";
    $certConfig = DadosNFe::getCertificado();
    $pfxContent = file_get_contents($certConfig['arquivo']);
    $certificate = Certificate::readPfx($pfxContent, $certConfig['senha']);
    echo "   ✅ Certificado carregado\n";

    // 2. CONFIGURAR TOOLS PARA PRODUÇÃO
    echo "\n2️⃣ Configurando para PRODUÇÃO...\n";
    $emitente = DadosNFe::getEmitente();
    $config = [
        "atualizacao" => date('Y-m-d H:i:s'),
        "tpAmb" => 1, // 🚨 PRODUÇÃO
        "razaosocial" => $emitente['razaosocial'],
        "cnpj" => $emitente['cnpj'],
        "siglaUF" => $emitente['endereco']['uf'],
        "schemes" => "PL_009_V4",
        "versao" => "4.00"
    ];

    $configJson = json_encode($config);
    $tools = new Tools($configJson, $certificate);
    echo "   ✅ Tools configurada para PRODUÇÃO\n";

    // 3. TESTAR SEFAZ PRODUÇÃO
    echo "\n3️⃣ Testando SEFAZ PRODUÇÃO...\n";
    $statusResponse = $tools->sefazStatus();
    $stdStatus = new Standardize($statusResponse);
    $statusArray = $stdStatus->toArray();

    if ($statusArray['cStat'] == '107') {
        echo "   ✅ SEFAZ-SP PRODUÇÃO ONLINE\n";
    } else {
        echo "   ❌ PROBLEMA SEFAZ: " . $statusArray['xMotivo'] . "\n";
        throw new Exception("SEFAZ indisponível para produção");
    }

    // 4. GERAR XML PARA PRODUÇÃO
    echo "\n4️⃣ Gerando XML para PRODUÇÃO...\n";
    echo "   🚀 Executando gerador...\n";

    $output = shell_exec('php emissor_simplificado.php 2>&1');
    echo "   📋 Resultado: " . ($output ? "Gerado" : "Erro") . "\n";

    // 5. CARREGAR E ASSINAR XML
    echo "\n5️⃣ Carregando XML para PRODUÇÃO...\n";
    $xmlFile = 'nfe_dmb_simplificado.xml';

    if (!file_exists($xmlFile)) {
        throw new Exception("XML não encontrado: $xmlFile");
    }

    $xml = file_get_contents($xmlFile);

    // Verificar se é ambiente de produção
    if (strpos($xml, '<tpAmb>1</tpAmb>') === false) {
        throw new Exception("XML não está configurado para PRODUÇÃO!");
    }

    echo "   ✅ XML de PRODUÇÃO carregado\n";

    // 6. ASSINAR XML
    echo "\n6️⃣ Assinando XML...\n";
    $xmlAssinado = $tools->signNFe($xml);
    file_put_contents('nfe_PRODUCAO_assinado.xml', $xmlAssinado);
    echo "   ✅ XML assinado e salvo: nfe_PRODUCAO_assinado.xml\n";

    // 7. CONFIRMAÇÃO FINAL
    echo "\n🚨 CONFIRMAÇÃO FINAL - NFe REAL 🚨\n";
    echo "===================================\n";
    echo "⚠️  AMBIENTE: PRODUÇÃO (REAL)\n";
    echo "💰 VALOR: R$ 4.232,00\n";
    echo "🏢 DESTINATÁRIO: DMB Construções Ltda\n";
    echo "📋 NFe: 4001 (será consumido na sequência)\n";
    echo "🗓️  VENCIMENTO: 22/10/2025\n";
    echo "⚖️  TERÁ VALOR FISCAL LEGAL\n";
    echo "\n🚨 ÚLTIMA CONFIRMAÇÃO:\n";
    echo "Digite 'CONFIRMO ENVIO REAL' para prosseguir: ";

    $confirmacao = trim(fgets(STDIN));

    if ($confirmacao === 'CONFIRMO ENVIO REAL') {
        echo "\n8️⃣ ENVIANDO NFe REAL...\n";
        echo "   🚨 PROCESSAMENTO EM PRODUÇÃO\n";

        $idLote = date('YmdHis');

        // ENVIAR COM PROCESSAMENTO SÍNCRONO
        $response = $tools->sefazEnviaLote([$xmlAssinado], $idLote, 1);

        // Salvar resposta
        file_put_contents('resposta_PRODUCAO_real.xml', $response);
        echo "   📁 Resposta salva: resposta_PRODUCAO_real.xml\n";

        $std = new Standardize($response);
        $resultado = $std->toArray();

        echo "\n📊 RESULTADO NFe REAL:\n";
        echo "======================\n";

        if (isset($resultado['protNFe']['infProt'])) {
            $protNFe = $resultado['protNFe']['infProt'];
            $status = $protNFe['cStat'];
            $motivo = $protNFe['xMotivo'];
            $chave = $protNFe['chNFe'] ?? 'N/A';

            echo "Status: $status - $motivo\n";
            echo "Chave: $chave\n";

            if ($status == '100') {
                $protocolo = $protNFe['nProt'];
                $dataAuth = $protNFe['dhRecbto'];

                echo "\n🎉 NFE REAL AUTORIZADA!\n";
                echo "========================\n";
                echo "✅ Status: AUTORIZADA (REAL)\n";
                echo "🔑 Chave: $chave\n";
                echo "📋 Protocolo: $protocolo\n";
                echo "📅 Autorizada: $dataAuth\n";
                echo "💰 Valor: R$ 4.232,00\n";
                echo "⚖️  VALOR FISCAL LEGAL\n";

                // NFe completa real
                $nfeCompleta = $tools->addProtocol($xmlAssinado, $response);
                file_put_contents('nfe_REAL_AUTORIZADA.xml', $nfeCompleta);
                echo "📁 NFe real: nfe_REAL_AUTORIZADA.xml\n";

                echo "\n🏆 NFe REAL EMITIDA COM SUCESSO!\n";
                echo "Agora pode ser consultada no portal da SEFAZ-SP.\n";
                echo "Chave para consulta: $chave\n";

            } else {
                echo "\n❌ NFE REAL REJEITADA\n";
                echo "Código: $status\n";
                echo "Motivo: $motivo\n";

                file_put_contents('nfe_real_ERRO.xml', $response);
                echo "📁 Erro salvo: nfe_real_ERRO.xml\n";
            }

        } else {
            echo "❌ Resposta inesperada\n";
            print_r($resultado);
        }

    } else {
        echo "\n⏹️ ENVIO CANCELADO\n";
        echo "NFe não foi emitida em produção.\n";
    }

} catch (Exception $e) {
    echo "\n❌ ERRO: " . $e->getMessage() . "\n";
    echo "Linha: " . $e->getLine() . "\n";
}

echo "\n" . str_repeat("=", 50) . "\n";
echo "Processo de emissão REAL finalizado\n";