<?php
/**
 * Sistema Automático de Emissão de NFe
 * Monitora pasta input/ e processa arquivos de texto automaticamente
 * Versão 2.0 - Com gerador XML baseado em modelos de produção
 */

require_once __DIR__ . '/vendor/autoload.php';
require_once __DIR__ . '/XMLGenerator.php';
require_once __DIR__ . '/TextParser.php';

use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;

class NFeWatcher {
    
    private $config;
    private $inputDir;
    private $outputDir;
    private $processedDir;
    private $logsDir;
    private $errorsDir;
    private $tools;
    private $xmlGenerator;
    private $textParser;
    private $certificatePassword;
    
    public function __construct() {
        // Carrega configurações
        $this->config = require __DIR__ . '/config.php';
        
        // Configura pastas
        $this->inputDir = $this->config['pastas']['input'];
        $this->outputDir = $this->config['pastas']['output'];
        $this->processedDir = $this->config['pastas']['processed'];
        $this->logsDir = $this->config['pastas']['logs'];
        $this->errorsDir = $this->config['pastas']['errors'];
        
        // Cria pastas se não existirem
        foreach ($this->config['pastas'] as $pasta) {
            if (!is_dir($pasta)) {
                mkdir($pasta, 0777, true);
            }
        }
        
        $this->certificatePassword = $this->config['certificado']['senha'];
        
        $this->setupNFePHP();
        $this->xmlGenerator = new XMLGenerator();
        $this->textParser = new TextParser();
        
        $ambiente = $this->config['ambiente'] == 1 ? 'PRODUÇÃO' : 'HOMOLOGAÇÃO';
        $this->log("Sistema iniciado - v2.0 - Ambiente: $ambiente");
    }
    
    private function setupNFePHP() {
        // Configuração baseada no config.php
        $config = [
            'atualizacao' => date('Y-m-d H:i:s'),
            'tpAmb' => $this->config['ambiente'], // 1=Produção, 2=Homologação
            'razaosocial' => $this->config['emitente']['razao_social'],
            'siglaUF' => $this->config['nfephp']['siglaUF'],
            'cnpj' => $this->config['emitente']['cnpj'],
            'schemes' => $this->config['nfephp']['schemes'],
            'versao' => $this->config['nfephp']['versao'],
            'tokenIBPT' => $this->config['nfephp']['tokenIBPT'],
            'CSC' => $this->config['nfephp']['CSC'],
            'CSCid' => $this->config['nfephp']['CSCid'],
            'proxyConf' => [
                'proxyIp' => '',
                'proxyPort' => '',
                'proxyUser' => '',
                'proxyPass' => ''
            ]
        ];
        
        // Certificado
        $certificatePath = __DIR__ . '/' . $this->config['certificado']['arquivo'];
        if (!file_exists($certificatePath)) {
            // Tenta o certificado da pasta principal
            $certificatePath = dirname(__DIR__) . '/MP_COMERCIO_DE_TINTAS_EPOXI - ate 19 09 2026 - Senha Mar180123.pfx';
        }
        
        if (!file_exists($certificatePath)) {
            throw new Exception("Certificado digital não encontrado!");
        }
        
        $pfxContent = file_get_contents($certificatePath);
        $certificate = Certificate::readPfx($pfxContent, $this->certificatePassword);
        
        $this->tools = new Tools(json_encode($config), $certificate);
        $this->tools->model('55');
        
        $ambiente = $this->config['ambiente'] == 1 ? 'PRODUÇÃO' : 'HOMOLOGAÇÃO';
        $this->log("NFePHP configurado - Modo $ambiente");
    }
    
    public function start() {
        $ambiente = $this->config['ambiente'] == 1 ? 'PRODUÇÃO' : 'HOMOLOGAÇÃO';
        $ambienteEmoji = $this->config['ambiente'] == 1 ? '🔴' : '🟡';
        
        echo "🔄 Sistema NFe Automático v2.0 iniciado...\n";
        echo "📁 Monitorando pasta: {$this->inputDir}\n";
        echo "$ambienteEmoji Ambiente: $ambiente\n";
        echo "✅ Usando modelos XML validados em produção\n\n";
        
        if ($this->config['ambiente'] == 2) {
            echo "⚠️  ATENÇÃO: Modo HOMOLOGAÇÃO ativo!\n";
            echo "   - Use dados fictícios\n";
            echo "   - Nome do cliente deve ser: NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL\n\n";
        }
        
        while (true) {
            $files = glob($this->inputDir . '*.txt');
            
            foreach ($files as $file) {
                $this->log("Arquivo detectado: " . basename($file));
                $this->processFile($file);
            }
            
            sleep($this->config['processamento']['intervalo_verificacao']);
        }
    }
    
    private function processFile($filePath) {
        try {
            $fileName = basename($filePath);
            echo "📄 Processando: $fileName\n";
            
            // 1. Parse do arquivo usando o novo parser
            $data = $this->textParser->parseFile($filePath);
            $this->log("Dados extraídos: " . json_encode($data));
            
            // 2. Adicionar ambiente ao data
            $data['ambiente'] = $this->config['ambiente'];
            
            // 3. Gerar XML usando o gerador baseado em modelos de produção
            $xml = $this->xmlGenerator->generateNFeXML($data);
            $this->log("XML gerado com sucesso");
            
            // 3. Assinar XML
            $xmlSigned = $this->tools->signNFe($xml);
            $this->log("XML assinado com sucesso");
            
            // 4. Enviar para SEFAZ - PROCESSAMENTO SÍNCRONO
            $idLote = str_pad(rand(1, 999999999999999), 15, '0', STR_PAD_LEFT);
            $response = $this->tools->sefazEnviaLote([$xmlSigned], $idLote, 1);
            $this->log("Resposta SEFAZ recebida");
            
            // 5. Processar resposta
            $result = $this->processResponse($response, $xmlSigned);
            
            // 6. Salvar arquivos
            $timestamp = date('Ymd_His');
            $nfeNum = $data['numero'] ?? 'AUTO';
            
            $xmlFile = $this->outputDir . "NFe_{$nfeNum}_{$timestamp}.xml";
            $responseFile = $this->outputDir . "NFe_{$nfeNum}_{$timestamp}_response.xml";
            
            file_put_contents($xmlFile, $xmlSigned);
            file_put_contents($responseFile, $response);
            
            // 7. Se autorizada, gerar protocolo
            if (strpos($result, '100') !== false) {
                $protocolado = $this->tools->protocolar($xmlSigned, $response);
                $protocFile = $this->outputDir . "NFe_{$nfeNum}_{$timestamp}_prot.xml";
                file_put_contents($protocFile, $protocolado);
                $this->log("NFe protocolada salva: $protocFile");
            }
            
            // 8. Mover arquivo processado
            $processedFile = $this->processedDir . $timestamp . '_' . $fileName;
            rename($filePath, $processedFile);
            
            $this->log("✅ Arquivo processado: $fileName - $result");
            echo "✅ NFe processada: NFe $nfeNum - $result\n";
            
        } catch (\Exception $e) {
            $errorMsg = "❌ Erro ao processar $fileName: " . $e->getMessage();
            $this->log($errorMsg);
            echo $errorMsg . "\n";
            
            // Move arquivo com erro para pasta de erros
            if (!is_dir($this->errorsDir)) mkdir($this->errorsDir, 0777, true);
            
            $errorFile = $this->errorsDir . date('Ymd_His') . '_' . basename($filePath);
            if (file_exists($filePath)) {
                rename($filePath, $errorFile);
            }
        }
    }
    
    private function processResponse($response, $xmlSigned) {
        try {
            $dom = new \DOMDocument('1.0', 'UTF-8');
            $dom->loadXML($response);
            
            $cStat = '';
            $xMotivo = '';
            $nProt = '';
            $dhRecbto = '';
            
            // Busca status do processamento
            $infProt = $dom->getElementsByTagName('infProt')->item(0);
            if ($infProt) {
                $cStat = $infProt->getElementsByTagName('cStat')->item(0)->nodeValue;
                $xMotivo = $infProt->getElementsByTagName('xMotivo')->item(0)->nodeValue;
                
                if ($cStat == '100') { // Autorizada
                    $nProt = $infProt->getElementsByTagName('nProt')->item(0)->nodeValue;
                    $dhRecbto = $infProt->getElementsByTagName('dhRecbto')->item(0)->nodeValue;
                }
            } else {
                // Tenta buscar do retorno do lote
                $cStatNodes = $dom->getElementsByTagName('cStat');
                if ($cStatNodes->length > 0) {
                    $cStat = $cStatNodes->item(0)->nodeValue;
                    
                    $xMotivoNodes = $dom->getElementsByTagName('xMotivo');
                    if ($xMotivoNodes->length > 0) {
                        $xMotivo = $xMotivoNodes->item(0)->nodeValue;
                    }
                }
            }
            
            $status = "Status: $cStat - $xMotivo";
            if ($nProt) {
                $status .= " | Protocolo: $nProt";
            }
            if ($dhRecbto) {
                $status .= " | Autorizada em: $dhRecbto";
            }
            
            return $status;
            
        } catch (\Exception $e) {
            return "Erro ao processar resposta: " . $e->getMessage();
        }
    }
    
    private function log($message) {
        $logFile = $this->logsDir . 'nfe_' . date('Y-m-d') . '.log';
        $timestamp = date('Y-m-d H:i:s');
        file_put_contents($logFile, "[$timestamp] $message\n", FILE_APPEND);
    }
}

// Iniciar o sistema
try {
    $watcher = new NFeWatcher();
    $watcher->start();
} catch (\Exception $e) {
    echo "❌ Erro fatal: " . $e->getMessage() . "\n";
}
?>