<?php

// Dados estruturados para emissão de NFe
// Baseado na análise dos arquivos: DANFE N 3066.pdf, XML e Cadastral-1.pdf

class DadosNFe {

    // ========== DADOS DO EMITENTE (MP COMERCIO DE TINTAS EPOXI) ==========
    public static function getEmitente() {
        return [
            'razaosocial' => 'MP COMERCIO DE TINTAS EPOXI LTDA',
            'nomefantasia' => 'A CASA DO EPOXI',
            'cnpj' => '14674829000184',
            'ie' => '118563285111',
            'endereco' => [
                'logradouro' => 'Rua Siqueira Bueno',
                'numero' => '1326',
                'bairro' => 'Mooca',
                'municipio' => 'São Paulo',
                'uf' => 'SP',
                'cep' => '03173010',
                'codigomunicipio' => '3550308' // São Paulo/SP
            ],
            'regime' => 1, // 1=Simples Nacional
            'crt' => 1 // Simples Nacional
        ];
    }

    // ========== DADOS DO DESTINATÁRIO (DMB CONSTRUÇÕES) ==========
    public static function getDestinatario() {
        return [
            'razaosocial' => 'DMB Construções Ltda EPP',
            'cnpj' => '47152982000109',
            'ie' => '206797914110',
            'endereco' => [
                'logradouro' => 'Al Venezuela',
                'numero' => '458',
                'bairro' => 'Alphaville',
                'municipio' => 'Barueri',
                'uf' => 'SP',
                'cep' => '06470280',
                'codigomunicipio' => '3505708' // Barueri/SP
            ],
            'telefone' => '1197383680',
            'email' => 'comercial@dmbconstrutora.com.br'
        ];
    }

    // ========== CONFIGURAÇÃO DA NFE ==========
    public static function getConfigNFe() {
        return [
            'natureza' => 'Venda de mercadoria adquirida ou recebida de terceiros',
            'serie' => 1,
            'cfop' => 5405, // Venda de mercadoria adquirida ou recebida de terceiros
            'finalidade' => 1, // NFe normal
            'ambiente' => 1, // 1=PRODUÇÃO, 2=Homologação
            'modalidadefrete' => 1, // Por conta do destinatário
            'formapagamento' => '05', // Crédito Loja
            'prazopagamento' => 28, // dias
        ];
    }

    // ========== CATÁLOGO DE PRODUTOS DISPONÍVEIS ==========
    public static function getCatalogoProdutos() {
        return [
            3 => [
                'codigo' => '3',
                'descricao' => 'TINTA EPOXI DUPLA FUNÇÃO 15L CINZA CLARO',
                'ncm' => '32089010',
                'unidade' => 'UN',
                'valor_unitario' => 1405.00
            ],
            4 => [
                'codigo' => '4',
                'descricao' => 'TINTA EPOXI DUPLA FUNÇÃO 3L CINZA CLARO',
                'ncm' => '32089010',
                'unidade' => 'LT',
                'valor_unitario' => 281.00
            ],
            57 => [
                'codigo' => '57',
                'descricao' => 'CATALISADOR 3 LTS',
                'ncm' => '32089010',
                'unidade' => 'UN',
                'valor_unitario' => 80.00
            ],
            58 => [
                'codigo' => '58',
                'descricao' => 'CATALISADOR 600ML',
                'ncm' => '32089010',
                'unidade' => 'UN',
                'valor_unitario' => 19.00
            ],
            135 => [
                'codigo' => '135',
                'descricao' => 'TINTA EPÓXI DUPLA FUNÇÃO 15L AMARELO SEG',
                'ncm' => '32089010',
                'unidade' => 'LT',
                'valor_unitario' => 1405.00
            ],
            139 => [
                'codigo' => '139',
                'descricao' => 'TINTA EPÓXI DUPLA FUNÇÃO 15L AZUL QUADRA',
                'ncm' => '32089010',
                'unidade' => 'LT',
                'valor_unitario' => 1405.00
            ],
            142 => [
                'codigo' => '142',
                'descricao' => 'TINTA EPOXI DUPLA FUNÇÃO 3L BRANCO',
                'ncm' => '32089010',
                'unidade' => 'LT',
                'valor_unitario' => 340.00
            ],
            143 => [
                'codigo' => '143',
                'descricao' => 'TINTA EPÓXI DUPLA FUNÇÃO 15L BRANCO',
                'ncm' => '32089010',
                'unidade' => 'LT',
                'valor_unitario' => 1405.00
            ],
            147 => [
                'codigo' => '147',
                'descricao' => 'TINTA EPÓXI DUPLA FUNÇÃO 15L VERMELHO',
                'ncm' => '32089010',
                'unidade' => 'LT',
                'valor_unitario' => 1405.00
            ]
        ];
    }

    // ========== DADOS FISCAIS PADRÃO (baseado no XML de referência) ==========
    public static function getDadosFiscais() {
        return [
            // ICMS - Simples Nacional CSOSN 101
            'csosn_icms' => '101', // Tributada pelo Simples Nacional com permissão de crédito
            'orig' => '0', // Nacional
            'pCredSN' => '0.00', // Alíquota aplicável de cálculo do crédito
            'vCredICMSSN' => '0.00', // Valor crédito do ICMS que pode ser aproveitado

            // IPI
            'cEnq' => '999', // Enquadramento padrão
            'cst_ipi' => '99', // Outros
            'pIPI' => '0.00', // Alíquota 0%
            'vIPI' => '0.00',

            // PIS
            'cst_pis' => '99', // Outros
            'pPIS' => '0.00',
            'vPIS' => '0.00',

            // COFINS
            'cst_cofins' => '99', // Outros
            'pCOFINS' => '0.00',
            'vCOFINS' => '0.00'
        ];
    }

    // ========== INFORMAÇÕES ADICIONAIS PADRÃO ==========
    public static function getInformacoesAdicionais() {
        return 'DOCUMENTO EMITIDO POR ME OU EPP OPTANTE PELO SIMPLES NACIONAL NÃO GERA DIREITO A CRÉDITO FISCAL DE ISS E IPI. CONF ART 313 RICMS';
    }

    // ========== CONFIGURAÇÃO DO CERTIFICADO ==========
    public static function getCertificado() {
        return [
            'arquivo' => 'MP_COMERCIO_AES.pfx',
            'senha' => 'Mar180123'
        ];
    }
}