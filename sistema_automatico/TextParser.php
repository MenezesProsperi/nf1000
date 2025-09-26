<?php
/**
 * Parser de arquivos texto para dados de NFe
 * Converte informações em texto para estrutura de dados PHP
 */

class TextParser {
    
    /**
     * Parse de arquivo texto com formato flexível
     * Aceita múltiplos formatos de entrada
     */
    public function parseFile($filePath) {
        $content = file_get_contents($filePath);
        
        // Detecta o tipo de formato
        if (strpos($content, 'JSON:') !== false) {
            return $this->parseJSON($content);
        } elseif (strpos($content, '<?xml') !== false) {
            return $this->parseXMLInput($content);
        } else {
            return $this->parseKeyValue($content);
        }
    }
    
    /**
     * Parse formato chave:valor
     * Exemplo:
     * numero_nfe: 1234
     * cliente_nome: João Silva
     * cliente_cnpj: 12345678000190
     */
    private function parseKeyValue($content) {
        $data = [
            'numero' => null,
            'serie' => '1',
            'naturezaOperacao' => 'Venda de mercadoria',
            'ambiente' => '1', // Produção
            'dest' => [],
            'produtos' => [],
            'transp' => ['modFrete' => '0'],
            'pagamento' => [],
            'infAdic' => ''
        ];
        
        $lines = explode("\n", $content);
        $produtoAtual = null;
        $indiceProduto = 0;
        
        foreach ($lines as $line) {
            $line = trim($line);
            if (empty($line) || strpos($line, '#') === 0) continue;
            
            if (strpos($line, ':') === false) continue;
            
            list($key, $value) = array_map('trim', explode(':', $line, 2));
            $key = strtolower(str_replace(' ', '_', $key));
            
            // Número e série da NFe
            if (in_array($key, ['numero_nfe', 'numero', 'nf', 'nota'])) {
                $data['numero'] = $value;
            }
            elseif (in_array($key, ['serie'])) {
                $data['serie'] = $value;
            }
            
            // Natureza da operação
            elseif (in_array($key, ['natureza_operacao', 'natureza', 'operacao'])) {
                $data['naturezaOperacao'] = $value;
            }
            
            // Dados do cliente/destinatário
            elseif (in_array($key, ['cliente_nome', 'destinatario_nome', 'cliente', 'destinatario'])) {
                $data['dest']['nome'] = $value;
            }
            elseif (in_array($key, ['cliente_cnpj', 'destinatario_cnpj', 'cnpj'])) {
                $data['dest']['documento'] = preg_replace('/\D/', '', $value);
            }
            elseif (in_array($key, ['cliente_cpf', 'destinatario_cpf', 'cpf'])) {
                $data['dest']['documento'] = preg_replace('/\D/', '', $value);
            }
            elseif (in_array($key, ['cliente_ie', 'destinatario_ie', 'ie', 'inscricao_estadual'])) {
                $data['dest']['ie'] = preg_replace('/\D/', '', $value);
                $data['dest']['indIEDest'] = '1'; // Contribuinte ICMS
            }
            elseif (in_array($key, ['cliente_endereco', 'destinatario_endereco', 'endereco', 'logradouro'])) {
                $data['dest']['logradouro'] = $value;
            }
            elseif (in_array($key, ['cliente_numero', 'destinatario_numero', 'numero_endereco'])) {
                $data['dest']['numero'] = $value;
            }
            elseif (in_array($key, ['cliente_complemento', 'destinatario_complemento', 'complemento'])) {
                $data['dest']['complemento'] = $value;
            }
            elseif (in_array($key, ['cliente_bairro', 'destinatario_bairro', 'bairro'])) {
                $data['dest']['bairro'] = $value;
            }
            elseif (in_array($key, ['cliente_cidade', 'destinatario_cidade', 'cidade', 'municipio'])) {
                $data['dest']['municipio'] = $value;
            }
            elseif (in_array($key, ['cliente_codigo_cidade', 'codigo_municipio', 'cod_municipio'])) {
                $data['dest']['codigoMunicipio'] = $value;
            }
            elseif (in_array($key, ['cliente_uf', 'destinatario_uf', 'uf', 'estado'])) {
                $data['dest']['uf'] = strtoupper($value);
            }
            elseif (in_array($key, ['cliente_cep', 'destinatario_cep', 'cep'])) {
                $data['dest']['cep'] = preg_replace('/\D/', '', $value);
            }
            elseif (in_array($key, ['cliente_telefone', 'destinatario_telefone', 'telefone', 'fone'])) {
                $data['dest']['telefone'] = $value;
            }
            elseif (in_array($key, ['cliente_email', 'destinatario_email', 'email'])) {
                $data['dest']['email'] = $value;
            }
            
            // Produtos - detecta início de novo produto
            elseif (in_array($key, ['produto', 'item', 'produto_codigo', 'codigo_produto'])) {
                if ($produtoAtual !== null) {
                    $data['produtos'][] = $this->finalizarProduto($produtoAtual);
                }
                $produtoAtual = [
                    'codigo' => $value ?: 'PROD-' . ($indiceProduto + 1),
                    'cfop' => '5102', // CFOP padrão venda
                    'ncm' => '32089010', // NCM padrão tintas
                    'unidade' => 'UN',
                    'origem' => '0',
                    'icms' => ['csosn' => '102'] // Simples Nacional sem crédito
                ];
                $indiceProduto++;
            }
            elseif ($produtoAtual !== null) {
                // Propriedades do produto atual
                if (in_array($key, ['produto_descricao', 'descricao', 'nome_produto'])) {
                    $produtoAtual['descricao'] = $value;
                }
                elseif (in_array($key, ['produto_ncm', 'ncm'])) {
                    $produtoAtual['ncm'] = preg_replace('/\D/', '', $value);
                }
                elseif (in_array($key, ['produto_cfop', 'cfop'])) {
                    $produtoAtual['cfop'] = $value;
                }
                elseif (in_array($key, ['produto_unidade', 'unidade', 'un'])) {
                    $produtoAtual['unidade'] = strtoupper($value);
                }
                elseif (in_array($key, ['produto_quantidade', 'quantidade', 'qtd', 'qtde'])) {
                    $produtoAtual['quantidade'] = floatval(str_replace(',', '.', $value));
                }
                elseif (in_array($key, ['produto_valor_unitario', 'valor_unitario', 'preco_unitario', 'valor'])) {
                    $produtoAtual['valorUnitario'] = floatval(str_replace(',', '.', $value));
                }
                elseif (in_array($key, ['produto_valor_total', 'valor_total', 'total'])) {
                    $produtoAtual['valorTotal'] = floatval(str_replace(',', '.', $value));
                }
                elseif (in_array($key, ['produto_ean', 'ean', 'codigo_barras'])) {
                    $produtoAtual['ean'] = $value;
                }
            }
            
            // Transporte
            elseif (in_array($key, ['modalidade_frete', 'mod_frete', 'frete'])) {
                $modFrete = strtolower($value);
                if (strpos($modFrete, 'cif') !== false) {
                    $data['transp']['modFrete'] = '0';
                } elseif (strpos($modFrete, 'fob') !== false) {
                    $data['transp']['modFrete'] = '1';
                } else {
                    $data['transp']['modFrete'] = $value;
                }
            }
            elseif (in_array($key, ['transportadora_nome', 'transportadora'])) {
                if (!isset($data['transp']['transportadora'])) {
                    $data['transp']['transportadora'] = [];
                }
                $data['transp']['transportadora']['nome'] = $value;
            }
            elseif (in_array($key, ['transportadora_cnpj'])) {
                if (!isset($data['transp']['transportadora'])) {
                    $data['transp']['transportadora'] = [];
                }
                $data['transp']['transportadora']['cnpj'] = preg_replace('/\D/', '', $value);
            }
            
            // Pagamento
            elseif (in_array($key, ['forma_pagamento', 'pagamento', 'tipo_pagamento'])) {
                $tipoPag = $this->mapearFormaPagamento($value);
                $data['pagamento']['detalhes'][] = [
                    'indicador' => '0',
                    'tipo' => $tipoPag,
                    'valor' => 0 // Será calculado depois
                ];
            }
            elseif (in_array($key, ['prazo_pagamento', 'prazo', 'vencimento'])) {
                if (strpos(strtolower($value), 'vista') !== false) {
                    $data['pagamento']['indicador'] = '0';
                } else {
                    $data['pagamento']['indicador'] = '1';
                }
            }
            
            // Informações adicionais
            elseif (in_array($key, ['observacoes', 'obs', 'informacoes_adicionais', 'info_adicional'])) {
                $data['infAdic'] .= "\n" . $value;
            }
        }
        
        // Adiciona último produto se houver
        if ($produtoAtual !== null) {
            $data['produtos'][] = $this->finalizarProduto($produtoAtual);
        }
        
        // Valida e completa dados
        return $this->validarDados($data);
    }
    
    /**
     * Parse de JSON embutido no arquivo
     */
    private function parseJSON($content) {
        $jsonStart = strpos($content, '{');
        $jsonEnd = strrpos($content, '}');
        
        if ($jsonStart !== false && $jsonEnd !== false) {
            $json = substr($content, $jsonStart, $jsonEnd - $jsonStart + 1);
            $decoded = json_decode($json, true);
            
            if ($decoded) {
                return $this->validarDados($decoded);
            }
        }
        
        throw new Exception("Não foi possível fazer parse do JSON no arquivo");
    }
    
    /**
     * Parse de XML simplificado
     */
    private function parseXMLInput($content) {
        $xml = simplexml_load_string($content);
        if (!$xml) {
            throw new Exception("Não foi possível fazer parse do XML no arquivo");
        }
        
        // Converte XML para array associativo
        $json = json_encode($xml);
        $array = json_decode($json, true);
        
        return $this->validarDados($array);
    }
    
    /**
     * Finaliza dados do produto calculando totais
     */
    private function finalizarProduto($produto) {
        // Calcula valor total se não informado
        if (!isset($produto['valorTotal']) && isset($produto['quantidade']) && isset($produto['valorUnitario'])) {
            $produto['valorTotal'] = $produto['quantidade'] * $produto['valorUnitario'];
        }
        
        // Se não tem quantidade mas tem total e unitário
        if (!isset($produto['quantidade']) && isset($produto['valorTotal']) && isset($produto['valorUnitario'])) {
            $produto['quantidade'] = $produto['valorTotal'] / $produto['valorUnitario'];
        }
        
        // Valores padrão
        if (!isset($produto['descricao'])) {
            $produto['descricao'] = 'PRODUTO ' . $produto['codigo'];
        }
        
        if (!isset($produto['quantidade'])) {
            $produto['quantidade'] = 1;
        }
        
        if (!isset($produto['valorUnitario']) && isset($produto['valorTotal'])) {
            $produto['valorUnitario'] = $produto['valorTotal'] / $produto['quantidade'];
        }
        
        if (!isset($produto['valorTotal'])) {
            $produto['valorTotal'] = 100; // Valor padrão
            $produto['valorUnitario'] = $produto['valorTotal'] / $produto['quantidade'];
        }
        
        // Calcula crédito ICMS se CSOSN 101
        if ($produto['icms']['csosn'] == '101') {
            $produto['icms']['pCredSN'] = 2.56;
            $produto['icms']['vCredICMSSN'] = $produto['valorTotal'] * 0.0256;
        }
        
        return $produto;
    }
    
    /**
     * Mapeia texto para código de forma de pagamento
     */
    private function mapearFormaPagamento($texto) {
        $texto = strtolower($texto);
        
        $mapeamento = [
            'dinheiro' => '01',
            'cheque' => '02',
            'cartao_credito' => '03',
            'cartao_debito' => '04',
            'credito_loja' => '05',
            'vale_alimentacao' => '10',
            'vale_refeicao' => '11',
            'vale_presente' => '12',
            'vale_combustivel' => '13',
            'duplicata' => '14',
            'boleto' => '15',
            'deposito' => '16',
            'pix' => '17',
            'transferencia' => '18',
            'cashback' => '19',
            'sem_pagamento' => '90',
            'outros' => '99'
        ];
        
        foreach ($mapeamento as $key => $codigo) {
            if (strpos($texto, $key) !== false) {
                return $codigo;
            }
        }
        
        // Termos alternativos
        if (strpos($texto, 'vista') !== false) return '01';
        if (strpos($texto, 'prazo') !== false) return '15';
        if (strpos($texto, 'cartao') !== false && strpos($texto, 'cred') !== false) return '03';
        if (strpos($texto, 'cartao') !== false && strpos($texto, 'deb') !== false) return '04';
        
        return '99'; // Outros
    }
    
    /**
     * Valida e completa dados faltantes
     */
    private function validarDados($data) {
        // Número da NFe
        if (!isset($data['numero']) || !$data['numero']) {
            $data['numero'] = rand(1000, 9999);
        }
        
        // Destinatário - completa dados faltantes
        if (!isset($data['dest']['nome'])) {
            $data['dest']['nome'] = 'CONSUMIDOR NAO IDENTIFICADO';
        }
        
        if (!isset($data['dest']['documento'])) {
            $data['dest']['documento'] = '00000000000';
        }
        
        // Se é homologação ou CNPJ genérico, marca como consumidor final
        if (isset($data['ambiente']) && $data['ambiente'] == 2) {
            $data['consumidorFinal'] = '1'; // É consumidor final
        }
        if (isset($data['dest']['documento']) && substr($data['dest']['documento'], 0, 8) == '99999999') {
            $data['consumidorFinal'] = '1'; // É consumidor final
            $data['dest']['indIEDest'] = '9'; // Não contribuinte
        }
        
        // Endereço padrão se não informado
        if (!isset($data['dest']['logradouro'])) {
            $data['dest']['logradouro'] = 'RUA TESTE';
            $data['dest']['numero'] = '0';
            $data['dest']['bairro'] = 'CENTRO';
            $data['dest']['municipio'] = 'SAO PAULO';
            $data['dest']['codigoMunicipio'] = '3550308';
            $data['dest']['uf'] = 'SP';
            $data['dest']['cep'] = '01000000';
        }
        
        // Código do município baseado na UF e nome
        if (!isset($data['dest']['codigoMunicipio']) && isset($data['dest']['uf'])) {
            $data['dest']['codigoMunicipio'] = $this->buscarCodigoMunicipio(
                $data['dest']['municipio'] ?? 'SAO PAULO',
                $data['dest']['uf']
            );
        }
        
        // Produtos - garante que tem pelo menos um
        if (empty($data['produtos'])) {
            $data['produtos'][] = [
                'codigo' => 'PROD-001',
                'descricao' => 'PRODUTO TESTE',
                'ncm' => '32089010',
                'cfop' => '5102',
                'unidade' => 'UN',
                'quantidade' => 1,
                'valorUnitario' => 100,
                'valorTotal' => 100,
                'origem' => '0',
                'icms' => [
                    'csosn' => '102'
                ]
            ];
        }
        
        // Ajusta pagamento
        if (!isset($data['pagamento']['detalhes']) || empty($data['pagamento']['detalhes'])) {
            $totalNF = array_sum(array_column($data['produtos'], 'valorTotal'));
            $data['pagamento']['detalhes'] = [
                [
                    'indicador' => '0',
                    'tipo' => '01', // Dinheiro
                    'valor' => $totalNF
                ]
            ];
        } else {
            // Ajusta valores dos pagamentos
            $totalNF = array_sum(array_column($data['produtos'], 'valorTotal'));
            foreach ($data['pagamento']['detalhes'] as &$pag) {
                if ($pag['valor'] == 0) {
                    $pag['valor'] = $totalNF;
                }
            }
        }
        
        return $data;
    }
    
    /**
     * Busca código do município (simplificado - principais cidades)
     */
    private function buscarCodigoMunicipio($nome, $uf) {
        $municipios = [
            'SP' => [
                'SAO PAULO' => '3550308',
                'CAMPINAS' => '3509502',
                'SANTOS' => '3548500',
                'BARUERI' => '3505708',
                'INDAIAL' => '4208302',
                'PARAPUA' => '3536208'
            ],
            'RJ' => [
                'RIO DE JANEIRO' => '3304557',
                'NITEROI' => '3303302'
            ],
            'MG' => [
                'BELO HORIZONTE' => '3106200',
                'UBERLANDIA' => '3170206'
            ],
            'SC' => [
                'FLORIANOPOLIS' => '4205407',
                'JOINVILLE' => '4209102',
                'INDAIAL' => '4208302'
            ]
        ];
        
        $nomeUpper = strtoupper(preg_replace('/[^A-Z\s]/', '', $nome));
        
        if (isset($municipios[$uf][$nomeUpper])) {
            return $municipios[$uf][$nomeUpper];
        }
        
        // Código padrão para São Paulo/SP
        return '3550308';
    }
}