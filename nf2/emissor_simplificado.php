<?php

// Emissor NFe Simplificado - Baseado nos exemplos do sped-nfe

require_once 'sped-nfe/vendor/autoload.php';
require_once 'dados_nfe.php';

use NFePHP\Common\Certificate;
use NFePHP\NFe\MakeDev;
use NFePHP\NFe\Tools;

echo "🎯 EMISSOR NFE SIMPLIFICADO\n";
echo "============================\n\n";

try {
    // Certificado
    $certConfig = DadosNFe::getCertificado();
    $pfxContent = file_get_contents($certConfig['arquivo']);
    $certificate = Certificate::readPfx($pfxContent, $certConfig['senha']);
    echo "✅ Certificado carregado\n";

    // Criar MakeDev
    $mk = new MakeDev('PL_009_V4');
    $mk->setOnlyAscii(false);
    echo "✅ MakeDev inicializado\n";

    // Produtos da venda
    $produtos = [
        [
            'codigo' => 'RAL6017-15L',
            'descricao' => 'TINTA EPOXI DUPLA FUNÇÃO 15L RAL 6017',
            'ncm' => '32089010',
            'unidade' => 'UN',
            'quantidade' => 2,
            'valor_unitario' => 1375.20
        ],
        [
            'codigo' => 'CAT-3L',
            'descricao' => 'CATALISADOR 3 LTS',
            'ncm' => '32089010',
            'unidade' => 'UN',
            'quantidade' => 2,
            'valor_unitario' => 343.80
        ],
        [
            'codigo' => 'RAL3013-3L',
            'descricao' => 'TINTA EPOXI DUPLA FUNÇÃO 3L RAL 3013',
            'ncm' => '32089010',
            'unidade' => 'UN',
            'quantidade' => 2,
            'valor_unitario' => 319.00
        ],
        [
            'codigo' => 'CAT-0.6L',
            'descricao' => 'CATALISADOR 600ML',
            'ncm' => '32089010',
            'unidade' => 'UN',
            'quantidade' => 2,
            'valor_unitario' => 78.00
        ]
    ];

    // Calcular total
    $valorTotal = array_sum(array_map(fn($p) => $p['quantidade'] * $p['valor_unitario'], $produtos));

    echo "📦 Valor total: R$ " . number_format($valorTotal, 2, ',', '.') . "\n\n";

    // TAG infNFe
    $infNFe = $mk->taginfNFe((object)[
        'Id' => null,
        'versao' => '4.00'
    ]);

    // TAG ide - Identificação
    $numeroNFe = 4001; // Número sequencial da NFe (máximo 9 dígitos)
    $codigoNumerico = rand(10000000, 99999999); // Código numérico aleatório 8 dígitos
    $mk->tagide((object)[
        'cUF' => 35, // São Paulo
        'cNF' => $codigoNumerico,
        'natOp' => 'Venda de mercadoria adquirida ou recebida de terceiros',
        'mod' => 55,
        'serie' => 1,
        'nNF' => $numeroNFe,
        'dhEmi' => null,
        'tpNF' => 1, // Saída
        'idDest' => 1, // Operação interna (SP para SP - Barueri)
        'cMunFG' => 3550308, // São Paulo
        'tpImp' => 1,
        'tpEmis' => 1,
        'cDV' => null,
        'tpAmb' => 1, // PRODUÇÃO
        'finNFe' => 1,
        'indFinal' => 0, // Não é consumidor final
        'indPres' => 0,
        'procEmi' => 0,
        'verProc' => '1.0'
    ]);

    echo "✅ TAG ide criada\n";

    // TAG emit - Emitente
    $emitente = DadosNFe::getEmitente();
    $mk->tagemit((object)[
        'xNome' => $emitente['razaosocial'],
        'xFant' => $emitente['nomefantasia'],
        'CNPJ' => $emitente['cnpj'],
        'IE' => $emitente['ie'],
        'CRT' => $emitente['crt']
    ]);

    $mk->tagenderEmit((object)[
        'xLgr' => $emitente['endereco']['logradouro'],
        'nro' => $emitente['endereco']['numero'],
        'xBairro' => $emitente['endereco']['bairro'],
        'cMun' => $emitente['endereco']['codigomunicipio'],
        'xMun' => $emitente['endereco']['municipio'],
        'UF' => $emitente['endereco']['uf'],
        'CEP' => $emitente['endereco']['cep'],
        'cPais' => 1058,
        'xPais' => 'BRASIL'
    ]);

    echo "✅ TAG emit criada\n";

    // TAG dest - Destinatário
    $destinatario = DadosNFe::getDestinatario();
    $mk->tagdest((object)[
        'xNome' => $destinatario['razaosocial'],
        'CNPJ' => $destinatario['cnpj'],
        'indIEDest' => 1, // 1=Contribuinte ICMS
        'IE' => $destinatario['ie'],
        'email' => $destinatario['email']
    ]);

    $mk->tagenderDest((object)[
        'xLgr' => $destinatario['endereco']['logradouro'],
        'nro' => $destinatario['endereco']['numero'],
        'xBairro' => $destinatario['endereco']['bairro'],
        'cMun' => $destinatario['endereco']['codigomunicipio'],
        'xMun' => $destinatario['endereco']['municipio'],
        'UF' => $destinatario['endereco']['uf'],
        'CEP' => $destinatario['endereco']['cep'],
        'cPais' => 1058,
        'xPais' => 'BRASIL',
        'fone' => $destinatario['telefone']
    ]);

    echo "✅ TAG dest criada\n";

    // Produtos
    $fiscal = DadosNFe::getDadosFiscais();
    foreach ($produtos as $index => $produto) {
        $item = $index + 1;
        $valorItem = $produto['quantidade'] * $produto['valor_unitario'];

        // TAG prod
        $mk->tagprod((object)[
            'item' => $item,
            'cProd' => $produto['codigo'],
            'cEAN' => 'SEM GTIN',
            'xProd' => $produto['descricao'],
            'NCM' => $produto['ncm'],
            'CFOP' => 5405,
            'uCom' => $produto['unidade'],
            'qCom' => number_format($produto['quantidade'], 4, '.', ''),
            'vUnCom' => number_format($produto['valor_unitario'], 2, '.', ''),
            'vProd' => number_format($valorItem, 2, '.', ''),
            'cEANTrib' => 'SEM GTIN',
            'uTrib' => $produto['unidade'],
            'qTrib' => number_format($produto['quantidade'], 4, '.', ''),
            'vUnTrib' => number_format($produto['valor_unitario'], 2, '.', ''),
            'indTot' => 1
        ]);

        // TAG ICMS - CSOSN 101
        $mk->tagICMSSN((object)[
            'item' => $item,
            'orig' => $fiscal['orig'],
            'CSOSN' => $fiscal['csosn_icms'],
            'pCredSN' => $fiscal['pCredSN'],
            'vCredICMSSN' => $fiscal['vCredICMSSN']
        ]);

        // TAG IPI
        $mk->tagIPI((object)[
            'item' => $item,
            'cEnq' => $fiscal['cEnq'],
            'CST' => $fiscal['cst_ipi'],
            'vBC' => number_format($valorItem, 2, '.', ''),
            'pIPI' => $fiscal['pIPI'],
            'vIPI' => $fiscal['vIPI']
        ]);

        // TAG PIS
        $mk->tagPIS((object)[
            'item' => $item,
            'CST' => $fiscal['cst_pis'],
            'vBC' => $fiscal['vPIS'],
            'pPIS' => $fiscal['pPIS'],
            'vPIS' => $fiscal['vPIS']
        ]);

        // TAG COFINS
        $mk->tagCOFINS((object)[
            'item' => $item,
            'CST' => $fiscal['cst_cofins'],
            'vBC' => $fiscal['vCOFINS'],
            'pCOFINS' => $fiscal['pCOFINS'],
            'vCOFINS' => $fiscal['vCOFINS']
        ]);

        echo "✅ Item $item adicionado: {$produto['descricao']}\n";
    }

    // TAG total
    $mk->tagICMSTot((object)[
        'vBC' => '0.00',
        'vICMS' => '0.00',
        'vICMSDeson' => '0.00',
        'vBCST' => '0.00',
        'vST' => '0.00',
        'vProd' => number_format($valorTotal, 2, '.', ''),
        'vFrete' => '0.00',
        'vSeg' => '0.00',
        'vDesc' => '0.00',
        'vII' => '0.00',
        'vIPI' => '0.00',
        'vPIS' => '0.00',
        'vCOFINS' => '0.00',
        'vOutro' => '0.00',
        'vNF' => number_format($valorTotal, 2, '.', '')
    ]);

    echo "✅ TAG total criada\n";

    // TAG transp
    $mk->tagtransp((object)[
        'modFrete' => 1 // Por conta do destinatário
    ]);

    // TAG cobr
    $mk->tagfat((object)[
        'nFat' => $numeroNFe,
        'vOrig' => number_format($valorTotal, 2, '.', ''),
        'vDesc' => '0.00',
        'vLiq' => number_format($valorTotal, 2, '.', '')
    ]);

    $dataVencimento = date('Y-m-d', strtotime('+28 days'));
    $mk->tagdup((object)[
        'nDup' => '001',
        'dVenc' => $dataVencimento,
        'vDup' => number_format($valorTotal, 2, '.', '')
    ]);

    // TAG pag (deve vir após cobr)
    $mk->tagpag((object)[
        'vTroco' => '0.00'
    ]);

    // TAG detPag
    $mk->tagdetPag((object)[
        'indPag' => 1, // À prazo
        'tPag' => '15', // Boleto bancário
        'vPag' => number_format($valorTotal, 2, '.', '')
    ]);

    echo "✅ TAG pagamento criada (Boleto)\n";

    // TAG infAdic
    $infoAdicional = DadosNFe::getInformacoesAdicionais();
    $infoAdicional .= "\n\nVENDA DE TINTAS EPOXI RAL 6017 e RAL 3013 COM CATALISADORES SEPARADOS";
    $infoAdicional .= "\nPAGAMENTO: BOLETO BANCÁRIO EM 28 DIAS ÚTEIS";
    $infoAdicional .= "\nFRETE: POR CONTA DO DESTINATÁRIO";

    $mk->taginfAdic((object)[
        'infCpl' => $infoAdicional
    ]);

    echo "✅ TAG infAdic criada\n";

    // Gerar XML
    $xml = $mk->getXML();
    echo "✅ XML gerado com sucesso!\n";

    // Salvar arquivo
    file_put_contents('nfe_dmb_simplificado.xml', $xml);
    echo "✅ Arquivo salvo: nfe_dmb_simplificado.xml\n";

    echo "\n📊 RESUMO:\n";
    echo "NFe: $numeroNFe\n";
    echo "Valor: R$ " . number_format($valorTotal, 2, ',', '.') . "\n";
    echo "Vencimento: " . date('d/m/Y', strtotime($dataVencimento)) . "\n";
    echo "Ambiente: HOMOLOGAÇÃO\n";

    echo "\n🎯 XML PRONTO PARA ASSINATURA E ENVIO!\n";

} catch (Exception $e) {
    echo "❌ ERRO: " . $e->getMessage() . "\n";
    echo "Arquivo: " . $e->getFile() . ":" . $e->getLine() . "\n";
}