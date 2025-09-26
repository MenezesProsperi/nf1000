<?php
/**
 * Arquivo de Configuração do Sistema de NFe
 * Altere aqui para mudar entre PRODUÇÃO e HOMOLOGAÇÃO
 */

return [
    // ====================================
    // AMBIENTE
    // ====================================
    // 1 = Produção (NFe real)
    // 2 = Homologação (testes)
    'ambiente' => 2, // HOMOLOGAÇÃO PARA TESTES
    
    // ====================================
    // CERTIFICADO DIGITAL
    // ====================================
    'certificado' => [
        'arquivo' => 'certificado.pfx',
        'senha' => 'Mar180123'
    ],
    
    // ====================================
    // DADOS DO EMITENTE (MP TINTAS)
    // ====================================
    'emitente' => [
        'razao_social' => 'MP COMERCIO DE TINTAS EPOXI LTDA',
        'nome_fantasia' => 'A CASA DO EPOXI',
        'cnpj' => '14674829000184',
        'ie' => '118563285111',
        'crt' => '1', // Simples Nacional
        'endereco' => [
            'logradouro' => 'Rua Siqueira Bueno',
            'numero' => '1326',
            'bairro' => 'Mooca',
            'codigo_municipio' => '3550308',
            'municipio' => 'São Paulo',
            'uf' => 'SP',
            'cep' => '03173010',
            'codigo_pais' => '1058',
            'pais' => 'BRASIL'
        ]
    ],
    
    // ====================================
    // CONFIGURAÇÕES NFePHP
    // ====================================
    'nfephp' => [
        'siglaUF' => 'SP',
        'schemes' => 'PL_009_V4',
        'versao' => '4.00',
        'tokenIBPT' => '',
        'CSC' => '',
        'CSCid' => ''
    ],
    
    // ====================================
    // CONFIGURAÇÕES DE PASTAS
    // ====================================
    'pastas' => [
        'input' => __DIR__ . '/input/',
        'output' => __DIR__ . '/output/',
        'processed' => __DIR__ . '/processed/',
        'errors' => __DIR__ . '/errors/',
        'logs' => __DIR__ . '/logs/'
    ],
    
    // ====================================
    // CONFIGURAÇÕES DE LOG
    // ====================================
    'log' => [
        'ativo' => true,
        'nivel' => 'DEBUG' // DEBUG, INFO, WARNING, ERROR
    ],
    
    // ====================================
    // CONFIGURAÇÕES DE PROCESSAMENTO
    // ====================================
    'processamento' => [
        'intervalo_verificacao' => 2, // segundos
        'processar_sincrono' => true,
        'timeout_sefaz' => 30 // segundos
    ]
];