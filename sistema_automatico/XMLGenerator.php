<?php
/**
 * Gerador de XML NFe baseado nos modelos de produção
 * Utiliza a estrutura exata que funcionou em produção
 */

class XMLGenerator {
    
    private $cNF; // Código numérico da NFe
    private $cDV; // Dígito verificador
    
    private $config = [
        'emit' => [
            'CNPJ' => '14674829000184',
            'xNome' => 'MP COMERCIO DE TINTAS EPOXI LTDA',
            'xFant' => 'A CASA DO EPOXI',
            'IE' => '118563285111',
            'CRT' => '1', // Simples Nacional
            'enderEmit' => [
                'xLgr' => 'Rua Siqueira Bueno',
                'nro' => '1326',
                'xBairro' => 'Mooca',
                'cMun' => '3550308',
                'xMun' => 'São Paulo',
                'UF' => 'SP',
                'CEP' => '03173010',
                'cPais' => '1058',
                'xPais' => 'BRASIL'
            ]
        ],
        'ide' => [
            'cUF' => '35', // São Paulo
            'mod' => '55', // NFe
            'serie' => '1',
            'tpNF' => '1', // Saída
            'cMunFG' => '3550308', // São Paulo
            'tpImp' => '1', // Retrato
            'tpEmis' => '1', // Emissão normal
            'cDV' => '0', // Será calculado
            'procEmi' => '0', // Aplicativo do contribuinte
            'verProc' => '1.0'
        ]
    ];
    
    /**
     * Gera XML completo da NFe baseado nos dados recebidos
     */
    public function generateNFeXML($data) {
        $nfeId = $this->generateNFeId($data);
        $xml = '<?xml version="1.0" encoding="UTF-8"?>';
        $xml .= '<NFe xmlns="http://www.portalfiscal.inf.br/nfe">';
        $xml .= '<infNFe Id="' . $nfeId . '" versao="4.00">';
        
        // IDE - Identificação da NFe
        $xml .= $this->generateIde($data);
        
        // EMIT - Emitente
        $xml .= $this->generateEmit();
        
        // DEST - Destinatário
        $xml .= $this->generateDest($data);
        
        // DET - Detalhamento de produtos
        $xml .= $this->generateDet($data);
        
        // TOTAL - Totais da NFe
        $xml .= $this->generateTotal($data);
        
        // TRANSP - Transporte
        $xml .= $this->generateTransp($data);
        
        // COBR - Cobrança (se houver)
        if (isset($data['cobranca']) && $data['cobranca']) {
            $xml .= $this->generateCobr($data);
        }
        
        // PAG - Pagamento
        $xml .= $this->generatePag($data);
        
        // INFADIC - Informações adicionais
        if (isset($data['infAdic']) && $data['infAdic']) {
            $xml .= $this->generateInfAdic($data);
        }
        
        $xml .= '</infNFe>';
        $xml .= '</NFe>';
        
        return $xml;
    }
    
    /**
     * Gera o ID único da NFe (chave de acesso)
     */
    private function generateNFeId($data) {
        $cUF = '35'; // SP
        $anoMes = date('ym');
        $cnpj = '14674829000184';
        $mod = '55';
        $serie = str_pad($data['serie'] ?? '1', 3, '0', STR_PAD_LEFT);
        $nNF = str_pad($data['numero'] ?? rand(1000, 9999), 9, '0', STR_PAD_LEFT);
        $tpEmis = '1';
        $cNF = str_pad($data['cNF'] ?? rand(10000000, 99999999), 8, '0', STR_PAD_LEFT);
        
        // Armazena o cNF para usar no IDE
        $this->cNF = $cNF;
        
        $chave = $cUF . $anoMes . $cnpj . $mod . $serie . $nNF . $tpEmis . $cNF;
        $dv = $this->calcularDV($chave);
        
        // Armazena o DV calculado
        $this->cDV = $dv;
        
        return 'NFe' . $chave . $dv;
    }
    
    /**
     * Calcula dígito verificador da chave
     */
    private function calcularDV($chave) {
        $multiplicadores = [2, 3, 4, 5, 6, 7, 8, 9];
        $i = 0;
        $soma = 0;
        
        for ($pos = strlen($chave) - 1; $pos >= 0; $pos--) {
            $soma += $chave[$pos] * $multiplicadores[$i];
            $i++;
            if ($i == 8) $i = 0;
        }
        
        $resto = $soma % 11;
        return ($resto == 0 || $resto == 1) ? 0 : (11 - $resto);
    }
    
    /**
     * Gera grupo IDE
     */
    private function generateIde($data) {
        $xml = '<ide>';
        $xml .= '<cUF>' . $this->config['ide']['cUF'] . '</cUF>';
        $xml .= '<cNF>' . $this->cNF . '</cNF>'; // Usar o cNF da chave
        $xml .= '<natOp>' . ($data['naturezaOperacao'] ?? 'Venda de mercadoria') . '</natOp>';
        $xml .= '<mod>' . $this->config['ide']['mod'] . '</mod>';
        $xml .= '<serie>' . ($data['serie'] ?? '1') . '</serie>';
        $xml .= '<nNF>' . ($data['numero'] ?? rand(1000, 9999)) . '</nNF>';
        $xml .= '<dhEmi>' . date('Y-m-d\TH:i:sP') . '</dhEmi>';
        
        // Data de saída se informada
        if (isset($data['dhSaiEnt'])) {
            $xml .= '<dhSaiEnt>' . $data['dhSaiEnt'] . '</dhSaiEnt>';
        }
        
        $xml .= '<tpNF>' . $this->config['ide']['tpNF'] . '</tpNF>';
        $xml .= '<idDest>' . ($data['idDest'] ?? '1') . '</idDest>'; // 1=Interno, 2=Interestadual
        $xml .= '<cMunFG>' . $this->config['ide']['cMunFG'] . '</cMunFG>';
        $xml .= '<tpImp>' . $this->config['ide']['tpImp'] . '</tpImp>';
        $xml .= '<tpEmis>' . $this->config['ide']['tpEmis'] . '</tpEmis>';
        $xml .= '<cDV>' . $this->cDV . '</cDV>'; // DV calculado
        $xml .= '<tpAmb>' . ($data['ambiente'] ?? '1') . '</tpAmb>'; // 1=Produção, 2=Homologação
        $xml .= '<finNFe>' . ($data['finalidade'] ?? '1') . '</finNFe>'; // 1=Normal
        $xml .= '<indFinal>' . ($data['consumidorFinal'] ?? '0') . '</indFinal>';
        $xml .= '<indPres>' . ($data['presenca'] ?? '3') . '</indPres>'; // 3=Teleatendimento
        
        // Indicador intermediador - OBRIGATÓRIO na NFe 4.00
        $xml .= '<indIntermed>' . ($data['indIntermed'] ?? '0') . '</indIntermed>'; // 0=Sem intermediador
        
        $xml .= '<procEmi>' . $this->config['ide']['procEmi'] . '</procEmi>';
        $xml .= '<verProc>' . $this->config['ide']['verProc'] . '</verProc>';
        
        // NFe referenciada (para devoluções/complementares)
        if (isset($data['nfeReferenciada'])) {
            $xml .= '<NFref><refNFe>' . $data['nfeReferenciada'] . '</refNFe></NFref>';
        }
        
        $xml .= '</ide>';
        
        return $xml;
    }
    
    /**
     * Gera grupo EMIT
     */
    private function generateEmit() {
        $xml = '<emit>';
        $xml .= '<CNPJ>' . $this->config['emit']['CNPJ'] . '</CNPJ>';
        $xml .= '<xNome>' . $this->config['emit']['xNome'] . '</xNome>';
        $xml .= '<xFant>' . $this->config['emit']['xFant'] . '</xFant>';
        
        $xml .= '<enderEmit>';
        $xml .= '<xLgr>' . $this->config['emit']['enderEmit']['xLgr'] . '</xLgr>';
        $xml .= '<nro>' . $this->config['emit']['enderEmit']['nro'] . '</nro>';
        $xml .= '<xBairro>' . $this->config['emit']['enderEmit']['xBairro'] . '</xBairro>';
        $xml .= '<cMun>' . $this->config['emit']['enderEmit']['cMun'] . '</cMun>';
        $xml .= '<xMun>' . $this->config['emit']['enderEmit']['xMun'] . '</xMun>';
        $xml .= '<UF>' . $this->config['emit']['enderEmit']['UF'] . '</UF>';
        $xml .= '<CEP>' . $this->config['emit']['enderEmit']['CEP'] . '</CEP>';
        $xml .= '<cPais>' . $this->config['emit']['enderEmit']['cPais'] . '</cPais>';
        $xml .= '<xPais>' . $this->config['emit']['enderEmit']['xPais'] . '</xPais>';
        $xml .= '</enderEmit>';
        
        $xml .= '<IE>' . $this->config['emit']['IE'] . '</IE>';
        $xml .= '<CRT>' . $this->config['emit']['CRT'] . '</CRT>';
        $xml .= '</emit>';
        
        return $xml;
    }
    
    /**
     * Gera grupo DEST
     */
    private function generateDest($data) {
        $xml = '<dest>';
        
        // CNPJ ou CPF
        if (strlen($data['dest']['documento'] ?? '') == 14) {
            $xml .= '<CNPJ>' . $data['dest']['documento'] . '</CNPJ>';
        } else {
            $xml .= '<CPF>' . $data['dest']['documento'] . '</CPF>';
        }
        
        $xml .= '<xNome>' . $data['dest']['nome'] . '</xNome>';
        
        $xml .= '<enderDest>';
        $xml .= '<xLgr>' . $data['dest']['logradouro'] . '</xLgr>';
        $xml .= '<nro>' . $data['dest']['numero'] . '</nro>';
        
        if (isset($data['dest']['complemento']) && $data['dest']['complemento']) {
            $xml .= '<xCpl>' . $data['dest']['complemento'] . '</xCpl>';
        }
        
        $xml .= '<xBairro>' . $data['dest']['bairro'] . '</xBairro>';
        $xml .= '<cMun>' . $data['dest']['codigoMunicipio'] . '</cMun>';
        $xml .= '<xMun>' . $data['dest']['municipio'] . '</xMun>';
        $xml .= '<UF>' . $data['dest']['uf'] . '</UF>';
        $xml .= '<CEP>' . str_replace('-', '', $data['dest']['cep']) . '</CEP>';
        $xml .= '<cPais>1058</cPais>';
        $xml .= '<xPais>BRASIL</xPais>';
        
        if (isset($data['dest']['telefone']) && $data['dest']['telefone']) {
            $xml .= '<fone>' . preg_replace('/\D/', '', $data['dest']['telefone']) . '</fone>';
        }
        
        $xml .= '</enderDest>';
        
        // Indicador IE destinatário
        $xml .= '<indIEDest>' . ($data['dest']['indIEDest'] ?? '9') . '</indIEDest>';
        
        // IE se contribuinte
        if (isset($data['dest']['ie']) && $data['dest']['ie']) {
            $xml .= '<IE>' . $data['dest']['ie'] . '</IE>';
        }
        
        // Email
        if (isset($data['dest']['email']) && $data['dest']['email']) {
            $xml .= '<email>' . $data['dest']['email'] . '</email>';
        }
        
        $xml .= '</dest>';
        
        return $xml;
    }
    
    /**
     * Gera grupo DET (produtos)
     */
    private function generateDet($data) {
        $xml = '';
        
        foreach ($data['produtos'] as $index => $produto) {
            $nItem = $index + 1;
            $xml .= '<det nItem="' . $nItem . '">';
            
            $xml .= '<prod>';
            $xml .= '<cProd>' . $produto['codigo'] . '</cProd>';
            $xml .= '<cEAN>' . ($produto['ean'] ?? 'SEM GTIN') . '</cEAN>';
            $xml .= '<xProd>' . $produto['descricao'] . '</xProd>';
            $xml .= '<NCM>' . $produto['ncm'] . '</NCM>';
            $xml .= '<CFOP>' . $produto['cfop'] . '</CFOP>';
            $xml .= '<uCom>' . $produto['unidade'] . '</uCom>';
            $xml .= '<qCom>' . number_format($produto['quantidade'], 4, '.', '') . '</qCom>';
            $xml .= '<vUnCom>' . number_format($produto['valorUnitario'], 4, '.', '') . '</vUnCom>';
            $xml .= '<vProd>' . number_format($produto['valorTotal'], 2, '.', '') . '</vProd>';
            $xml .= '<cEANTrib>' . ($produto['eanTrib'] ?? 'SEM GTIN') . '</cEANTrib>';
            $xml .= '<uTrib>' . ($produto['unidadeTrib'] ?? $produto['unidade']) . '</uTrib>';
            $xml .= '<qTrib>' . number_format($produto['quantidadeTrib'] ?? $produto['quantidade'], 4, '.', '') . '</qTrib>';
            $xml .= '<vUnTrib>' . number_format($produto['valorUnitarioTrib'] ?? $produto['valorUnitario'], 4, '.', '') . '</vUnTrib>';
            $xml .= '<indTot>1</indTot>'; // Compõe valor total
            $xml .= '</prod>';
            
            // Impostos
            $xml .= '<imposto>';
            
            // ICMS - Simples Nacional
            $xml .= '<ICMS>';
            if (isset($produto['icms']['csosn']) && $produto['icms']['csosn'] == '101') {
                $xml .= '<ICMSSN101>';
                $xml .= '<orig>' . ($produto['icms']['origem'] ?? '0') . '</orig>';
                $xml .= '<CSOSN>101</CSOSN>';
                $xml .= '<pCredSN>' . number_format($produto['icms']['pCredSN'] ?? 2.56, 2, '.', '') . '</pCredSN>';
                $xml .= '<vCredICMSSN>' . number_format($produto['icms']['vCredICMSSN'] ?? 0, 2, '.', '') . '</vCredICMSSN>';
                $xml .= '</ICMSSN101>';
            } else {
                // CSOSN 102 - Sem crédito
                $xml .= '<ICMSSN102>';
                $xml .= '<orig>' . ($produto['icms']['origem'] ?? '0') . '</orig>';
                $xml .= '<CSOSN>102</CSOSN>';
                $xml .= '</ICMSSN102>';
            }
            $xml .= '</ICMS>';
            
            // IPI
            $xml .= '<IPI>';
            $xml .= '<cEnq>999</cEnq>';
            $xml .= '<IPITrib>';
            $xml .= '<CST>99</CST>';
            $xml .= '<vBC>' . number_format($produto['valorTotal'], 2, '.', '') . '</vBC>';
            $xml .= '<pIPI>0.0000</pIPI>';
            $xml .= '<vIPI>0.00</vIPI>';
            $xml .= '</IPITrib>';
            $xml .= '</IPI>';
            
            // PIS
            $xml .= '<PIS>';
            $xml .= '<PISOutr>';
            $xml .= '<CST>99</CST>';
            $xml .= '<vBC>0.00</vBC>';
            $xml .= '<pPIS>0.0000</pPIS>';
            $xml .= '<vPIS>0.00</vPIS>';
            $xml .= '</PISOutr>';
            $xml .= '</PIS>';
            
            // COFINS
            $xml .= '<COFINS>';
            $xml .= '<COFINSOutr>';
            $xml .= '<CST>99</CST>';
            $xml .= '<vBC>0.00</vBC>';
            $xml .= '<pCOFINS>0.0000</pCOFINS>';
            $xml .= '<vCOFINS>0.00</vCOFINS>';
            $xml .= '</COFINSOutr>';
            $xml .= '</COFINS>';
            
            $xml .= '</imposto>';
            $xml .= '</det>';
        }
        
        return $xml;
    }
    
    /**
     * Gera grupo TOTAL
     */
    private function generateTotal($data) {
        $totalProdutos = 0;
        $totalCredICMS = 0;
        
        foreach ($data['produtos'] as $produto) {
            $totalProdutos += $produto['valorTotal'];
            if (isset($produto['icms']['vCredICMSSN'])) {
                $totalCredICMS += $produto['icms']['vCredICMSSN'];
            }
        }
        
        $xml = '<total>';
        $xml .= '<ICMSTot>';
        $xml .= '<vBC>0.00</vBC>';
        $xml .= '<vICMS>0.00</vICMS>';
        $xml .= '<vICMSDeson>0.00</vICMSDeson>';
        $xml .= '<vFCP>0.00</vFCP>';
        $xml .= '<vBCST>0.00</vBCST>';
        $xml .= '<vST>0.00</vST>';
        $xml .= '<vFCPST>0.00</vFCPST>';
        $xml .= '<vFCPSTRet>0.00</vFCPSTRet>';
        $xml .= '<vProd>' . number_format($totalProdutos, 2, '.', '') . '</vProd>';
        $xml .= '<vFrete>' . number_format($data['frete'] ?? 0, 2, '.', '') . '</vFrete>';
        $xml .= '<vSeg>' . number_format($data['seguro'] ?? 0, 2, '.', '') . '</vSeg>';
        $xml .= '<vDesc>' . number_format($data['desconto'] ?? 0, 2, '.', '') . '</vDesc>';
        $xml .= '<vII>0.00</vII>';
        $xml .= '<vIPI>0.00</vIPI>';
        $xml .= '<vIPIDevol>0.00</vIPIDevol>';
        $xml .= '<vPIS>0.00</vPIS>';
        $xml .= '<vCOFINS>0.00</vCOFINS>';
        $xml .= '<vOutro>' . number_format($data['outras'] ?? 0, 2, '.', '') . '</vOutro>';
        
        $totalNF = $totalProdutos + ($data['frete'] ?? 0) + ($data['seguro'] ?? 0) 
                 - ($data['desconto'] ?? 0) + ($data['outras'] ?? 0);
        
        $xml .= '<vNF>' . number_format($totalNF, 2, '.', '') . '</vNF>';
        $xml .= '</ICMSTot>';
        $xml .= '</total>';
        
        return $xml;
    }
    
    /**
     * Gera grupo TRANSP
     */
    private function generateTransp($data) {
        $xml = '<transp>';
        $xml .= '<modFrete>' . ($data['transp']['modFrete'] ?? '0') . '</modFrete>';
        
        // Transportadora se houver
        if (isset($data['transp']['transportadora'])) {
            $xml .= '<transporta>';
            $xml .= '<CNPJ>' . $data['transp']['transportadora']['cnpj'] . '</CNPJ>';
            $xml .= '<xNome>' . $data['transp']['transportadora']['nome'] . '</xNome>';
            $xml .= '<IE>' . $data['transp']['transportadora']['ie'] . '</IE>';
            $xml .= '<xEnder>' . $data['transp']['transportadora']['endereco'] . '</xEnder>';
            $xml .= '<xMun>' . $data['transp']['transportadora']['municipio'] . '</xMun>';
            $xml .= '<UF>' . $data['transp']['transportadora']['uf'] . '</UF>';
            $xml .= '</transporta>';
        }
        
        // Volumes se houver
        if (isset($data['transp']['volumes'])) {
            $xml .= '<vol>';
            $xml .= '<qVol>' . $data['transp']['volumes']['quantidade'] . '</qVol>';
            $xml .= '<esp>' . $data['transp']['volumes']['especie'] . '</esp>';
            $xml .= '<marca>' . $data['transp']['volumes']['marca'] . '</marca>';
            $xml .= '<pesoL>' . number_format($data['transp']['volumes']['pesoLiquido'], 3, '.', '') . '</pesoL>';
            $xml .= '<pesoB>' . number_format($data['transp']['volumes']['pesoBruto'], 3, '.', '') . '</pesoB>';
            $xml .= '</vol>';
        }
        
        $xml .= '</transp>';
        
        return $xml;
    }
    
    /**
     * Gera grupo COBR
     */
    private function generateCobr($data) {
        $xml = '<cobr>';
        
        // Fatura
        $xml .= '<fat>';
        $xml .= '<nFat>' . $data['cobranca']['numeroFatura'] . '</nFat>';
        $xml .= '<vOrig>' . number_format($data['cobranca']['valorOriginal'], 2, '.', '') . '</vOrig>';
        
        if (isset($data['cobranca']['desconto'])) {
            $xml .= '<vDesc>' . number_format($data['cobranca']['desconto'], 2, '.', '') . '</vDesc>';
        }
        
        $xml .= '<vLiq>' . number_format($data['cobranca']['valorLiquido'], 2, '.', '') . '</vLiq>';
        $xml .= '</fat>';
        
        // Duplicatas
        if (isset($data['cobranca']['duplicatas'])) {
            foreach ($data['cobranca']['duplicatas'] as $dup) {
                $xml .= '<dup>';
                $xml .= '<nDup>' . $dup['numero'] . '</nDup>';
                $xml .= '<dVenc>' . $dup['vencimento'] . '</dVenc>';
                $xml .= '<vDup>' . number_format($dup['valor'], 2, '.', '') . '</vDup>';
                $xml .= '</dup>';
            }
        }
        
        $xml .= '</cobr>';
        
        return $xml;
    }
    
    /**
     * Gera grupo PAG
     */
    private function generatePag($data) {
        $xml = '<pag>';
        
        if (isset($data['pagamento']['detalhes'])) {
            foreach ($data['pagamento']['detalhes'] as $pag) {
                $xml .= '<detPag>';
                $xml .= '<indPag>' . ($pag['indicador'] ?? '0') . '</indPag>';
                $xml .= '<tPag>' . $pag['tipo'] . '</tPag>';
                $xml .= '<vPag>' . number_format($pag['valor'], 2, '.', '') . '</vPag>';
                $xml .= '</detPag>';
            }
        } else {
            // Pagamento padrão
            $xml .= '<detPag>';
            $xml .= '<indPag>0</indPag>';
            $xml .= '<tPag>01</tPag>'; // Dinheiro
            
            $totalNF = 0;
            foreach ($data['produtos'] as $produto) {
                $totalNF += $produto['valorTotal'];
            }
            
            $xml .= '<vPag>' . number_format($totalNF, 2, '.', '') . '</vPag>';
            $xml .= '</detPag>';
        }
        
        $xml .= '</pag>';
        
        return $xml;
    }
    
    /**
     * Gera grupo INFADIC
     */
    private function generateInfAdic($data) {
        $xml = '<infAdic>';
        
        // Informações complementares padrão
        $infCpl = 'DOCUMENTO EMITIDO POR ME OU EPP OPTANTE PELO SIMPLES NACIONAL ';
        $infCpl .= 'NAO GERA DIREITO A CREDITO FISCAL DE ISS E IPI. CONF ART 313 RICMS';
        
        // Adiciona informações personalizadas
        if (isset($data['infAdic'])) {
            $infCpl .= "\n" . $data['infAdic'];
        }
        
        $xml .= '<infCpl>' . $infCpl . '</infCpl>';
        $xml .= '</infAdic>';
        
        return $xml;
    }
}