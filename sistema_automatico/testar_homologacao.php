<?php
/**
 * Script para testar emissão em HOMOLOGAÇÃO
 * Execute com: php testar_homologacao.php
 */

echo "========================================\n";
echo "    TESTE DE EMISSÃO EM HOMOLOGAÇÃO    \n";
echo "========================================\n\n";

// Verifica se o ambiente está em homologação
$config = require __DIR__ . '/config.php';

if ($config['ambiente'] != 2) {
    echo "⚠️  ATENÇÃO: O sistema está configurado para PRODUÇÃO!\n";
    echo "   Para testar em homologação, altere 'ambiente' => 2 em config.php\n\n";
    echo "Deseja continuar mesmo assim? (s/N): ";
    
    $handle = fopen("php://stdin", "r");
    $line = fgets($handle);
    
    if (trim($line) != 's' && trim($line) != 'S') {
        echo "Teste cancelado.\n";
        exit;
    }
}

echo "✓ Ambiente configurado: " . ($config['ambiente'] == 1 ? "PRODUÇÃO" : "HOMOLOGAÇÃO") . "\n";

// Verifica certificado
$certificatePath = __DIR__ . '/' . $config['certificado']['arquivo'];
if (!file_exists($certificatePath)) {
    $certificatePath = dirname(__DIR__) . '/MP_COMERCIO_DE_TINTAS_EPOXI - ate 19 09 2026 - Senha Mar180123.pfx';
}

if (file_exists($certificatePath)) {
    echo "✓ Certificado digital encontrado\n";
} else {
    echo "✗ Certificado digital NÃO encontrado!\n";
    echo "  Copie o arquivo .pfx para: " . __DIR__ . "/certificado.pfx\n";
    exit(1);
}

// Verifica composer
if (!file_exists(__DIR__ . '/vendor/autoload.php')) {
    echo "✗ Dependências não instaladas!\n";
    echo "  Execute: composer install\n";
    exit(1);
}
echo "✓ Dependências instaladas\n";

// Verifica pastas
foreach ($config['pastas'] as $nome => $pasta) {
    if (!is_dir($pasta)) {
        mkdir($pasta, 0777, true);
        echo "✓ Pasta criada: $nome\n";
    } else {
        echo "✓ Pasta existe: $nome\n";
    }
}

echo "\n";
echo "========================================\n";
echo "         PREPARANDO TESTE               \n";
echo "========================================\n\n";

// Copia arquivo de teste
$arquivoTeste = __DIR__ . '/teste_homologacao.txt';
$arquivoInput = $config['pastas']['input'] . 'teste_' . date('YmdHis') . '.txt';

if (!file_exists($arquivoTeste)) {
    echo "✗ Arquivo de teste não encontrado: teste_homologacao.txt\n";
    exit(1);
}

copy($arquivoTeste, $arquivoInput);
echo "✓ Arquivo de teste copiado para: input/\n";

echo "\n";
echo "========================================\n";
echo "         INICIANDO PROCESSAMENTO         \n";
echo "========================================\n\n";

echo "O sistema vai processar o arquivo de teste...\n";
echo "Aguarde 5 segundos...\n\n";

// Processa o arquivo diretamente
require_once __DIR__ . '/vendor/autoload.php';
require_once __DIR__ . '/XMLGenerator.php';
require_once __DIR__ . '/TextParser.php';

use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;

try {
    // Parser
    $parser = new TextParser();
    $data = $parser->parseFile($arquivoInput);
    echo "✓ Arquivo parseado com sucesso\n";
    
    // Adiciona ambiente
    $data['ambiente'] = $config['ambiente'];
    
    // Gerador XML
    $generator = new XMLGenerator();
    $xml = $generator->generateNFeXML($data);
    echo "✓ XML gerado com sucesso\n";
    
    // Configuração NFePHP
    $nfeConfig = [
        'atualizacao' => date('Y-m-d H:i:s'),
        'tpAmb' => $config['ambiente'],
        'razaosocial' => $config['emitente']['razao_social'],
        'siglaUF' => $config['nfephp']['siglaUF'],
        'cnpj' => $config['emitente']['cnpj'],
        'schemes' => $config['nfephp']['schemes'],
        'versao' => $config['nfephp']['versao'],
        'tokenIBPT' => '',
        'CSC' => '',
        'CSCid' => '',
        'proxyConf' => [
            'proxyIp' => '',
            'proxyPort' => '',
            'proxyUser' => '',
            'proxyPass' => ''
        ]
    ];
    
    // Certificado
    $pfxContent = file_get_contents($certificatePath);
    $certificate = Certificate::readPfx($pfxContent, $config['certificado']['senha']);
    
    // Tools
    $tools = new Tools(json_encode($nfeConfig), $certificate);
    $tools->model('55');
    
    // Assinar
    $xmlSigned = $tools->signNFe($xml);
    echo "✓ XML assinado digitalmente\n";
    
    // Salvar XML assinado
    $xmlFile = $config['pastas']['output'] . 'teste_' . date('YmdHis') . '_signed.xml';
    file_put_contents($xmlFile, $xmlSigned);
    echo "✓ XML salvo em: output/\n\n";
    
    echo "========================================\n";
    echo "         ENVIANDO PARA SEFAZ            \n";
    echo "========================================\n\n";
    
    // Enviar para SEFAZ
    $idLote = str_pad(rand(1, 999999999999999), 15, '0', STR_PAD_LEFT);
    echo "Enviando lote: $idLote\n";
    
    $response = $tools->sefazEnviaLote([$xmlSigned], $idLote, 1);
    
    // Salvar resposta
    $responseFile = $config['pastas']['output'] . 'teste_' . date('YmdHis') . '_response.xml';
    file_put_contents($responseFile, $response);
    echo "✓ Resposta salva em: output/\n\n";
    
    // Processar resposta
    $dom = new DOMDocument('1.0', 'UTF-8');
    $dom->loadXML($response);
    
    $cStat = '';
    $xMotivo = '';
    $nProt = '';
    
    $infProt = $dom->getElementsByTagName('infProt')->item(0);
    if ($infProt) {
        $cStat = $infProt->getElementsByTagName('cStat')->item(0)->nodeValue;
        $xMotivo = $infProt->getElementsByTagName('xMotivo')->item(0)->nodeValue;
        
        if ($cStat == '100') {
            $nProt = $infProt->getElementsByTagName('nProt')->item(0)->nodeValue;
        }
    } else {
        $cStatNodes = $dom->getElementsByTagName('cStat');
        if ($cStatNodes->length > 0) {
            $cStat = $cStatNodes->item(0)->nodeValue;
            
            $xMotivoNodes = $dom->getElementsByTagName('xMotivo');
            if ($xMotivoNodes->length > 0) {
                $xMotivo = $xMotivoNodes->item(0)->nodeValue;
            }
        }
    }
    
    echo "========================================\n";
    echo "            RESULTADO                   \n";
    echo "========================================\n\n";
    
    echo "Status: $cStat\n";
    echo "Motivo: $xMotivo\n";
    
    if ($cStat == '100') {
        echo "Protocolo: $nProt\n\n";
        echo "🎉 SUCESSO! NFe autorizada em HOMOLOGAÇÃO!\n";
        
        // Adicionar protocolo ao XML
        try {
            $protocolado = NFePHP\NFe\Complements::toAuthorize($xmlSigned, $response);
            $protocFile = $config['pastas']['output'] . 'teste_' . date('YmdHis') . '_protocolo.xml';
            file_put_contents($protocFile, $protocolado);
            echo "✓ NFe protocolada salva em: output/\n";
        } catch (Exception $e) {
            echo "✓ NFe autorizada com sucesso!\n";
        }
    } else {
        echo "\n⚠️  NFe não foi autorizada.\n";
        echo "Verifique o motivo acima e tente novamente.\n";
    }
    
    // Move arquivo processado
    $processedFile = $config['pastas']['processed'] . basename($arquivoInput);
    rename($arquivoInput, $processedFile);
    
} catch (Exception $e) {
    echo "\n❌ ERRO: " . $e->getMessage() . "\n\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
    
    // Move arquivo para erros
    if (file_exists($arquivoInput)) {
        $errorFile = $config['pastas']['errors'] . basename($arquivoInput);
        rename($arquivoInput, $errorFile);
    }
}

echo "\n========================================\n";
echo "          TESTE CONCLUÍDO               \n";
echo "========================================\n\n";

echo "Arquivos gerados:\n";
echo "- XMLs assinados em: output/\n";
echo "- Logs em: logs/\n";
echo "- Arquivo processado em: processed/\n";

if ($config['ambiente'] == 2) {
    echo "\n📝 Lembre-se: Em HOMOLOGAÇÃO as notas não têm valor fiscal!\n";
} else {
    echo "\n⚠️  ATENÇÃO: Você está em PRODUÇÃO! As notas são válidas!\n";
}