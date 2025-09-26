# PLANEJAMENTO - TÓPICO 5: MÓDULO DE GESTÃO DE PRODUTOS

## ANÁLISE DO ESTADO ATUAL

### PRODUTOS VALIDADOS NO SISTEMA
Com base na NFe 4001 autorizada, identificamos os produtos reais:

**Produtos Emitidos com Sucesso:**
1. **RAL6017-15L** - TINTA EPOXI DUPLA FUNÇÃO 15L RAL 6017
   - Quantidade: 2,0000 UN
   - Valor unitário: R$ 1.375,20
   - NCM: 32089010

2. **CAT-3L** - CATALISADOR 3 LTS
   - Quantidade: 2,0000 UN
   - Valor unitário: R$ 343,80
   - NCM: 32089010

3. **RAL3013-3L** - TINTA EPOXI DUPLA FUNÇÃO 3L RAL 3013
   - Quantidade: 2,0000 UN
   - Valor unitário: R$ 319,00
   - NCM: 32089010

4. **CAT-0.6L** - CATALISADOR 600ML
   - Quantidade: 2,0000 UN
   - Valor unitário: R$ 78,00
   - NCM: 32089010

### ANÁLISE DE PADRÕES IDENTIFICADOS
- **Nomenclatura:** Código RAL + Volume para tintas, CAT + Volume para catalisadores
- **NCM unificado:** 32089010 para todos os produtos (tintas)
- **Unidade comercial:** UN (unidade) para todos
- **CFOP padrão:** 5405 (venda mercadoria terceiros)

## VIABILIDADE TÉCNICA

### ESTRUTURA DE PRODUTOS PROPOSTA

**Baseado nos dados reais do sistema funcionando:**
```json
{
  "product_id": "uuid",
  "codigo": "RAL6017-15L",
  "nome": "TINTA EPOXI DUPLA FUNÇÃO",
  "tipo": "componente_a", // componente_a, componente_b, kit
  "especificacao": {
    "volume_litros": 15,
    "cor_ral": "6017",
    "cor_nome": "Verde Maio",
    "embalagem": "balde_15l"
  },
  "dimensoes": {
    "altura_cm": 29,
    "largura_cm": 28,
    "profundidade_cm": 28,
    "peso_kg": 21.0
  },
  "fiscal": {
    "ncm": "32089010",
    "cest": null,
    "unidade_comercial": "UN",
    "unidade_tributaria": "UN",
    "cfop_padrao": 5405
  },
  "precos": {
    "custo": 1000.00,
    "venda_padrao": 1375.20,
    "margem_percentual": 37.52
  },
  "configuracao": {
    "cor_editavel": true,
    "preco_editavel": true,
    "kit_component": false
  },
  "metadata": {
    "ativo": true,
    "created_at": "2025-09-24",
    "updated_at": "2025-09-24"
  }
}
```

### CATÁLOGO COMPLETO BASEADO EM DADOS REAIS

**Componentes A (Tintas Epóxi):**
```json
[
  {
    "codigo": "RAL-15L-BASE",
    "nome": "TINTA EPOXI DUPLA FUNÇÃO 15L",
    "tipo": "componente_a",
    "embalagem": "balde_15l",
    "volume": 15,
    "dimensoes": {"altura": 29, "largura": 28, "profundidade": 28, "peso": 21},
    "preco_base": 1375.20,
    "cores_disponiveis": [
      {"ral": "6017", "nome": "Verde Maio", "codigo_produto": "RAL6017-15L"},
      {"ral": "3013", "nome": "Vermelho Tomate", "codigo_produto": "RAL3013-15L"},
      {"ral": "7035", "nome": "Cinza Claro", "codigo_produto": "RAL7035-15L"},
      {"ral": "1023", "nome": "Amarelo Tráfego", "codigo_produto": "RAL1023-15L"},
      {"ral": "5015", "nome": "Azul Celeste", "codigo_produto": "RAL5015-15L"}
    ]
  },
  {
    "codigo": "RAL-3L-BASE",
    "nome": "TINTA EPOXI DUPLA FUNÇÃO 3L",
    "tipo": "componente_a",
    "embalagem": "galao_3l",
    "volume": 3,
    "dimensoes": {"altura": 19, "largura": 18, "profundidade": 18, "peso": 3.6},
    "preco_base": 319.00,
    "cores_disponiveis": [
      {"ral": "3013", "nome": "Vermelho Tomate", "codigo_produto": "RAL3013-3L"},
      {"ral": "6017", "nome": "Verde Maio", "codigo_produto": "RAL6017-3L"},
      // ... outras cores
    ]
  }
]
```

**Componentes B (Catalisadores):**
```json
[
  {
    "codigo": "CAT-3L",
    "nome": "CATALISADOR 3 LTS",
    "tipo": "componente_b",
    "embalagem": "galao_3l",
    "volume": 3,
    "dimensoes": {"altura": 19, "largura": 18, "profundidade": 18, "peso": 3},
    "preco": 343.80
  },
  {
    "codigo": "CAT-0.6L",
    "nome": "CATALISADOR 600ML",
    "tipo": "componente_b",
    "embalagem": "quartinho_600ml",
    "volume": 0.6,
    "dimensoes": {"altura": 9, "largura": 8, "profundidade": 8, "peso": 0.9},
    "preco": 78.00
  }
]
```

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: CATÁLOGO PRÉ-DEFINIDO

**1.1 Classe de Produtos**
```php
// models/Product.php
class Product {
    private const COLORS_RAL = [
        '6017' => 'Verde Maio',
        '3013' => 'Vermelho Tomate',
        '7035' => 'Cinza Claro',
        '1023' => 'Amarelo Tráfego',
        '5015' => 'Azul Celeste',
        '9010' => 'Branco Puro',
        '7016' => 'Cinza Antracita'
    ];

    private const PRODUCT_TEMPLATES = [
        'tinta_15l' => [
            'nome' => 'TINTA EPOXI DUPLA FUNÇÃO 15L',
            'tipo' => 'componente_a',
            'volume' => 15,
            'embalagem' => 'balde_15l',
            'dimensoes' => ['altura' => 29, 'largura' => 28, 'profundidade' => 28, 'peso' => 21],
            'ncm' => '32089010',
            'unidade' => 'UN',
            'preco_base' => 1375.20
        ],
        'tinta_3l' => [
            'nome' => 'TINTA EPOXI DUPLA FUNÇÃO 3L',
            'tipo' => 'componente_a',
            'volume' => 3,
            'embalagem' => 'galao_3l',
            'dimensoes' => ['altura' => 19, 'largura' => 18, 'profundidade' => 18, 'peso' => 3.6],
            'ncm' => '32089010',
            'unidade' => 'UN',
            'preco_base' => 319.00
        ],
        'catalisador_3l' => [
            'nome' => 'CATALISADOR 3 LTS',
            'tipo' => 'componente_b',
            'volume' => 3,
            'embalagem' => 'galao_3l',
            'dimensoes' => ['altura' => 19, 'largura' => 18, 'profundidade' => 18, 'peso' => 3],
            'ncm' => '32089010',
            'unidade' => 'UN',
            'preco' => 343.80
        ],
        'catalisador_600ml' => [
            'nome' => 'CATALISADOR 600ML',
            'tipo' => 'componente_b',
            'volume' => 0.6,
            'embalagem' => 'quartinho_600ml',
            'dimensoes' => ['altura' => 9, 'largura' => 8, 'profundidade' => 8, 'peso' => 0.9],
            'ncm' => '32089010',
            'unidade' => 'UN',
            'preco' => 78.00
        ]
    ];

    public static function generateProductCatalog(): array {
        $catalog = [];

        // Gerar tintas com todas as cores
        foreach (['tinta_15l', 'tinta_3l'] as $baseType) {
            $template = self::PRODUCT_TEMPLATES[$baseType];

            foreach (self::COLORS_RAL as $ral => $colorName) {
                $product = $template;
                $product['codigo'] = "RAL{$ral}-{$template['volume']}L";
                $product['descricao_completa'] = "{$template['nome']} RAL {$ral}";
                $product['cor'] = ['ral' => $ral, 'nome' => $colorName];
                $product['product_id'] = self::generateProductId($product['codigo']);

                $catalog[] = $product;
            }
        }

        // Adicionar catalisadores (sem variação de cor)
        foreach (['catalisador_3l', 'catalisador_600ml'] as $catalystType) {
            $product = self::PRODUCT_TEMPLATES[$catalystType];
            $product['codigo'] = $catalystType === 'catalisador_3l' ? 'CAT-3L' : 'CAT-0.6L';
            $product['descricao_completa'] = $product['nome'];
            $product['product_id'] = self::generateProductId($product['codigo']);

            $catalog[] = $product;
        }

        return $catalog;
    }

    public static function findByCode(string $code): ?array {
        $catalog = self::generateProductCatalog();

        foreach ($catalog as $product) {
            if ($product['codigo'] === $code) {
                return $product;
            }
        }

        return null;
    }

    public static function getAvailableColors(): array {
        return self::COLORS_RAL;
    }
}
```

**1.2 Sistema de Kits Automatizados**
```php
// models/ProductKit.php
class ProductKit {
    private const KIT_DEFINITIONS = [
        'kit_18l' => [
            'nome' => 'Kit Tinta Epóxi Dupla Função - 18L Total',
            'componentes' => [
                'componente_a' => ['volume' => 15, 'tipo' => 'tinta_15l'],
                'componente_b' => ['volume' => 3, 'tipo' => 'catalisador_3l']
            ],
            'volume_total' => 18,
            'proporcao_preco' => ['componente_a' => 0.75, 'componente_b' => 0.25]
        ],
        'kit_3.6l' => [
            'nome' => 'Kit Tinta Epóxi Dupla Função - 3.6L Total',
            'componentes' => [
                'componente_a' => ['volume' => 3, 'tipo' => 'tinta_3l'],
                'componente_b' => ['volume' => 0.6, 'tipo' => 'catalisador_600ml']
            ],
            'volume_total' => 3.6,
            'proporcao_preco' => ['componente_a' => 0.75, 'componente_b' => 0.25]
        ]
    ];

    public static function expandKit(string $kitType, string $colorRal, float $kitPrice): array {
        if (!isset(self::KIT_DEFINITIONS[$kitType])) {
            throw new InvalidArgumentException("Kit type não encontrado: {$kitType}");
        }

        $kitDef = self::KIT_DEFINITIONS[$kitType];
        $components = [];

        foreach ($kitDef['componentes'] as $componentType => $specs) {
            $basePrice = $kitPrice * $kitDef['proporcao_preco'][$componentType];

            if ($componentType === 'componente_a') {
                // Tinta - incluir cor
                $productCode = $specs['volume'] == 15 ? "RAL{$colorRal}-15L" : "RAL{$colorRal}-3L";
                $product = Product::findByCode($productCode);

                if ($product) {
                    $components[] = [
                        'codigo' => $productCode,
                        'descricao' => $product['descricao_completa'],
                        'quantidade' => 1,
                        'valor_unitario' => $basePrice,
                        'valor_total' => $basePrice,
                        'tipo' => 'componente_a',
                        'ncm' => $product['ncm'],
                        'unidade' => $product['unidade'],
                        'dimensoes' => $product['dimensoes']
                    ];
                }

            } else {
                // Catalisador - sem cor
                $productCode = $specs['volume'] == 3 ? 'CAT-3L' : 'CAT-0.6L';
                $product = Product::findByCode($productCode);

                if ($product) {
                    $components[] = [
                        'codigo' => $productCode,
                        'descricao' => $product['descricao_completa'],
                        'quantidade' => 1,
                        'valor_unitario' => $basePrice,
                        'valor_total' => $basePrice,
                        'tipo' => 'componente_b',
                        'ncm' => $product['ncm'],
                        'unidade' => $product['unidade'],
                        'dimensoes' => $product['dimensoes']
                    ];
                }
            }
        }

        return [
            'kit_info' => [
                'tipo' => $kitType,
                'nome' => $kitDef['nome'],
                'cor_ral' => $colorRal,
                'valor_total' => $kitPrice,
                'volume_total' => $kitDef['volume_total']
            ],
            'componentes' => $components
        ];
    }

    public static function getAvailableKits(): array {
        return array_keys(self::KIT_DEFINITIONS);
    }

    public static function calculateTotalDimensions(array $components): array {
        $totalWeight = 0;
        $totalVolumeCm3 = 0;
        $itemCount = 0;

        foreach ($components as $component) {
            $qty = $component['quantidade'];
            $dimensions = $component['dimensoes'];

            $totalWeight += $dimensions['peso'] * $qty;
            $itemVolumeCm3 = $dimensions['altura'] * $dimensions['largura'] * $dimensions['profundidade'];
            $totalVolumeCm3 += $itemVolumeCm3 * $qty;
            $itemCount += $qty;
        }

        return [
            'peso_total_kg' => $totalWeight,
            'volume_total_cm3' => $totalVolumeCm3,
            'volume_total_m3' => $totalVolumeCm3 / 1000000, // Conversão para m³
            'quantidade_volumes' => $itemCount,
            'especie_predominante' => $this->determinePredominantSpecies($components)
        ];
    }

    private static function determinePredominantSpecies(array $components): string {
        // Determinar se é mais "Balde" ou "Galão" baseado no volume
        $baldeCount = 0;
        $galaoCount = 0;

        foreach ($components as $component) {
            if ($component['dimensoes']['altura'] > 25) { // Altura típica de balde
                $baldeCount += $component['quantidade'];
            } else {
                $galaoCount += $component['quantidade'];
            }
        }

        return $baldeCount >= $galaoCount ? 'Balde' : 'Galão';
    }
}
```

### FASE 2: INTERFACE DE SELEÇÃO DE PRODUTOS

**2.1 HTML da Interface**
```html
<!-- Seção de produtos no formulário de NFe -->
<div class="products-section">
    <h3>Produtos</h3>

    <div class="product-selection-tabs">
        <ul class="nav-tabs">
            <li><a href="#kits-tab" class="active">Kits Completos</a></li>
            <li><a href="#components-tab">Componentes Avulsos</a></li>
        </ul>
    </div>

    <!-- Tab: Kits Completos -->
    <div id="kits-tab" class="tab-content active">
        <div class="kit-selector">
            <div class="form-row">
                <div class="form-group">
                    <label for="kit-type">Tipo do Kit</label>
                    <select id="kit-type" class="form-control">
                        <option value="">Selecione o kit...</option>
                        <option value="kit_18l">Kit 18L (Balde 15L + Catalisador 3L)</option>
                        <option value="kit_3.6l">Kit 3.6L (Galão 3L + Catalisador 600ml)</option>
                    </select>
                </div>

                <div class="form-group">
                    <label for="kit-color">Cor RAL</label>
                    <select id="kit-color" class="form-control" disabled>
                        <option value="">Selecione a cor...</option>
                        <!-- Populado via JavaScript -->
                    </select>
                </div>

                <div class="form-group">
                    <label for="kit-quantity">Quantidade</label>
                    <input type="number" id="kit-quantity" class="form-control"
                           min="1" value="1" disabled>
                </div>

                <div class="form-group">
                    <label for="kit-price">Preço do Kit (R$)</label>
                    <input type="number" id="kit-price" class="form-control"
                           step="0.01" min="0" disabled>
                </div>
            </div>

            <div class="kit-actions">
                <button type="button" class="btn btn-primary" id="add-kit-btn" disabled>
                    ➕ Adicionar Kit
                </button>
            </div>

            <!-- Preview do Kit -->
            <div id="kit-preview" class="kit-preview" style="display:none">
                <h4>Preview do Kit</h4>
                <div class="kit-components"></div>
                <div class="kit-totals"></div>
            </div>
        </div>
    </div>

    <!-- Tab: Componentes Avulsos -->
    <div id="components-tab" class="tab-content">
        <div class="component-selector">
            <div class="form-row">
                <div class="form-group">
                    <label for="component-type">Tipo de Componente</label>
                    <select id="component-type" class="form-control">
                        <option value="">Selecione...</option>
                        <option value="componente_a">Tinta Epóxi (Componente A)</option>
                        <option value="componente_b">Catalisador (Componente B)</option>
                    </select>
                </div>

                <div class="form-group">
                    <label for="component-size">Tamanho</label>
                    <select id="component-size" class="form-control" disabled>
                        <option value="">Selecione o tamanho...</option>
                    </select>
                </div>

                <div class="form-group" id="component-color-group" style="display:none">
                    <label for="component-color">Cor RAL</label>
                    <select id="component-color" class="form-control">
                        <!-- Populado via JavaScript -->
                    </select>
                </div>

                <div class="form-group">
                    <label for="component-quantity">Quantidade</label>
                    <input type="number" id="component-quantity" class="form-control"
                           min="1" value="1" disabled>
                </div>

                <div class="form-group">
                    <label for="component-price">Preço Unitário (R$)</label>
                    <input type="number" id="component-price" class="form-control"
                           step="0.01" min="0" disabled>
                </div>
            </div>

            <div class="component-actions">
                <button type="button" class="btn btn-primary" id="add-component-btn" disabled>
                    ➕ Adicionar Componente
                </button>
            </div>
        </div>
    </div>

    <!-- Lista de Produtos Adicionados -->
    <div class="products-list">
        <h4>Produtos Adicionados</h4>
        <div class="table-responsive">
            <table class="table" id="products-table">
                <thead>
                    <tr>
                        <th>Código</th>
                        <th>Descrição</th>
                        <th>Qtd</th>
                        <th>Vl. Unit.</th>
                        <th>Total</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody id="products-table-body">
                    <!-- Produtos serão inseridos via JavaScript -->
                </tbody>
                <tfoot>
                    <tr class="table-total">
                        <th colspan="4">Total Geral:</th>
                        <th id="total-value">R$ 0,00</th>
                        <th></th>
                    </tr>
                </tfoot>
            </table>
        </div>
    </div>
</div>
```

**2.2 JavaScript de Controle**
```javascript
// js/products/selector.js
class ProductSelector {
    constructor() {
        this.products = [];
        this.availableColors = {};
        this.kitDefinitions = {};

        this.initializeData();
        this.setupEventListeners();
    }

    async initializeData() {
        try {
            // Carregar cores disponíveis
            const colorsResponse = await fetch('/api/products/colors');
            this.availableColors = await colorsResponse.json();

            // Carregar definições de kits
            const kitsResponse = await fetch('/api/products/kits');
            this.kitDefinitions = await kitsResponse.json();

            this.populateColorSelects();

        } catch (error) {
            console.error('Erro ao carregar dados dos produtos:', error);
        }
    }

    setupEventListeners() {
        // Kit selector events
        document.getElementById('kit-type').addEventListener('change', (e) => {
            this.onKitTypeChange(e.target.value);
        });

        document.getElementById('kit-color').addEventListener('change', (e) => {
            this.onKitColorChange(e.target.value);
        });

        document.getElementById('kit-price').addEventListener('input', (e) => {
            this.updateKitPreview();
        });

        document.getElementById('add-kit-btn').addEventListener('click', () => {
            this.addKitToProducts();
        });

        // Component selector events
        document.getElementById('component-type').addEventListener('change', (e) => {
            this.onComponentTypeChange(e.target.value);
        });

        document.getElementById('component-size').addEventListener('change', (e) => {
            this.onComponentSizeChange(e.target.value);
        });

        document.getElementById('add-component-btn').addEventListener('click', () => {
            this.addComponentToProducts();
        });

        // Tab switching
        document.querySelectorAll('.nav-tabs a').forEach(tab => {
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                this.switchTab(e.target.getAttribute('href').substring(1));
            });
        });
    }

    onKitTypeChange(kitType) {
        if (!kitType) {
            this.disableKitFields();
            return;
        }

        // Habilitar campos
        ['kit-color', 'kit-quantity', 'kit-price'].forEach(id => {
            document.getElementById(id).disabled = false;
        });

        // Carregar preço sugerido
        this.loadSuggestedKitPrice(kitType);
    }

    onKitColorChange(colorRal) {
        if (colorRal) {
            document.getElementById('add-kit-btn').disabled = false;
            this.updateKitPreview();
        }
    }

    async updateKitPreview() {
        const kitType = document.getElementById('kit-type').value;
        const colorRal = document.getElementById('kit-color').value;
        const kitPrice = parseFloat(document.getElementById('kit-price').value);

        if (!kitType || !colorRal || !kitPrice) {
            document.getElementById('kit-preview').style.display = 'none';
            return;
        }

        try {
            const response = await fetch('/api/products/preview-kit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    kit_type: kitType,
                    color_ral: colorRal,
                    kit_price: kitPrice
                })
            });

            const preview = await response.json();

            if (preview.success) {
                this.displayKitPreview(preview.data);
            }

        } catch (error) {
            console.error('Erro ao gerar preview do kit:', error);
        }
    }

    displayKitPreview(kitData) {
        const previewDiv = document.getElementById('kit-preview');
        const componentsDiv = previewDiv.querySelector('.kit-components');
        const totalsDiv = previewDiv.querySelector('.kit-totals');

        // Mostrar componentes
        componentsDiv.innerHTML = kitData.componentes.map(comp => `
            <div class="kit-component">
                <strong>${comp.codigo}</strong> - ${comp.descricao}
                <br>
                <small>Qtd: ${comp.quantidade} | Valor: ${this.formatCurrency(comp.valor_unitario)}</small>
            </div>
        `).join('');

        // Mostrar totals
        const dimensions = kitData.dimensoes_totais;
        totalsDiv.innerHTML = `
            <div class="kit-totals-grid">
                <div>Volume Total: ${dimensions.volume_total_m3.toFixed(4)} m³</div>
                <div>Peso Total: ${dimensions.peso_total_kg} kg</div>
                <div>Volumes: ${dimensions.quantidade_volumes}</div>
                <div>Espécie: ${dimensions.especie_predominante}</div>
            </div>
        `;

        previewDiv.style.display = 'block';
    }

    async addKitToProducts() {
        const kitType = document.getElementById('kit-type').value;
        const colorRal = document.getElementById('kit-color').value;
        const quantity = parseInt(document.getElementById('kit-quantity').value);
        const kitPrice = parseFloat(document.getElementById('kit-price').value);

        try {
            const response = await fetch('/api/products/expand-kit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    kit_type: kitType,
                    color_ral: colorRal,
                    quantity: quantity,
                    kit_price: kitPrice
                })
            });

            const result = await response.json();

            if (result.success) {
                // Adicionar cada componente individualmente
                result.data.componentes.forEach(component => {
                    // Ajustar quantidade se kit quantity > 1
                    component.quantidade *= quantity;
                    component.valor_total = component.valor_unitario * component.quantidade;

                    this.products.push(component);
                });

                this.updateProductsTable();
                this.resetKitForm();

                this.showSuccess(`Kit adicionado com sucesso! ${result.data.componentes.length} componentes.`);
            } else {
                this.showError('Erro ao adicionar kit: ' + result.error);
            }

        } catch (error) {
            this.showError('Erro de comunicação: ' + error.message);
        }
    }

    updateProductsTable() {
        const tbody = document.getElementById('products-table-body');

        tbody.innerHTML = this.products.map((product, index) => `
            <tr data-product-index="${index}">
                <td>${product.codigo}</td>
                <td>${product.descricao}</td>
                <td>${product.quantidade}</td>
                <td>${this.formatCurrency(product.valor_unitario)}</td>
                <td>${this.formatCurrency(product.valor_total)}</td>
                <td>
                    <button class="btn btn-sm btn-danger" onclick="productSelector.removeProduct(${index})">
                        🗑️
                    </button>
                </td>
            </tr>
        `).join('');

        // Atualizar total geral
        const totalValue = this.products.reduce((sum, product) => sum + product.valor_total, 0);
        document.getElementById('total-value').textContent = this.formatCurrency(totalValue);
    }

    removeProduct(index) {
        if (confirm('Confirma a remoção deste produto?')) {
            this.products.splice(index, 1);
            this.updateProductsTable();
        }
    }

    getProducts() {
        return this.products;
    }

    // Utility methods
    formatCurrency(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    }

    showSuccess(message) {
        // Implementar notificação de sucesso
        alert(message); // Placeholder
    }

    showError(message) {
        // Implementar notificação de erro
        alert(message); // Placeholder
    }
}

// Inicializar quando página carregar
document.addEventListener('DOMContentLoaded', () => {
    window.productSelector = new ProductSelector();
});
```

### FASE 3: INTEGRAÇÃO COM SISTEMA DE NFe

**3.1 Endpoint de API para Produtos**
```php
// api/products/expand-kit.php
class ProductKitController {
    private $productService;

    public function expandKit() {
        $input = json_decode(file_get_contents('php://input'), true);

        try {
            $kitType = $input['kit_type'];
            $colorRal = $input['color_ral'];
            $quantity = $input['quantity'] ?? 1;
            $kitPrice = $input['kit_price'];

            // Validações
            $this->validateKitRequest($kitType, $colorRal, $kitPrice);

            // Expandir kit em componentes
            $kitData = ProductKit::expandKit($kitType, $colorRal, $kitPrice);

            // Calcular dimensões totais
            $totalDimensions = ProductKit::calculateTotalDimensions($kitData['componentes']);

            return $this->jsonResponse([
                'success' => true,
                'data' => array_merge($kitData, [
                    'dimensoes_totais' => $totalDimensions
                ])
            ]);

        } catch (Exception $e) {
            return $this->jsonError($e->getMessage());
        }
    }

    private function validateKitRequest(string $kitType, string $colorRal, float $kitPrice): void {
        $availableKits = ProductKit::getAvailableKits();
        if (!in_array($kitType, $availableKits)) {
            throw new InvalidArgumentException('Tipo de kit inválido');
        }

        $availableColors = Product::getAvailableColors();
        if (!isset($availableColors[$colorRal])) {
            throw new InvalidArgumentException('Cor RAL inválida');
        }

        if ($kitPrice <= 0) {
            throw new InvalidArgumentException('Preço deve ser maior que zero');
        }
    }
}
```

**3.2 Integração com Gerador de NFe**
```php
// services/NFeProductService.php
class NFeProductService {
    public function convertProductsToNFeItems(array $products): array {
        $nfeItems = [];

        foreach ($products as $index => $product) {
            $item = $index + 1;

            $nfeItems[] = [
                'item' => $item,
                'codigo' => $product['codigo'],
                'descricao' => $product['descricao'],
                'ncm' => $product['ncm'],
                'unidade_comercial' => $product['unidade'],
                'unidade_tributaria' => $product['unidade'],
                'quantidade' => $product['quantidade'],
                'valor_unitario' => $product['valor_unitario'],
                'valor_total' => $product['valor_total'],
                'cfop' => 5405, // Padrão para venda
                'dimensoes' => $product['dimensoes']
            ];
        }

        return $nfeItems;
    }

    public function calculateTransportData(array $products): array {
        $totalWeight = 0;
        $totalVolumeCm3 = 0;
        $totalItems = 0;
        $species = [];

        foreach ($products as $product) {
            $qty = $product['quantidade'];
            $dimensions = $product['dimensoes'];

            $totalWeight += $dimensions['peso'] * $qty;
            $volumeCm3 = $dimensions['altura'] * $dimensions['largura'] * $dimensions['profundidade'];
            $totalVolumeCm3 += $volumeCm3 * $qty;
            $totalItems += $qty;

            // Determinar espécie
            $species[] = $dimensions['altura'] > 25 ? 'Balde' : 'Galão';
        }

        $predominantSpecies = $this->getMostCommon($species);

        return [
            'quantidade_volumes' => $totalItems,
            'especie' => $predominantSpecies,
            'peso_bruto' => $totalWeight,
            'peso_liquido' => $totalWeight, // Assumindo igualdade para tintas
            'volume_m3' => $totalVolumeCm3 / 1000000
        ];
    }

    private function getMostCommon(array $array): string {
        $counts = array_count_values($array);
        arsort($counts);
        return array_key_first($counts);
    }
}
```

## VALIDAÇÕES E REGRAS DE NEGÓCIO

### VALIDAÇÕES OBRIGATÓRIAS

```php
// validation/ProductValidator.php
class ProductValidator {
    public function validateProductSelection(array $products): ValidationResult {
        $errors = [];
        $warnings = [];

        // Pelo menos um produto
        if (empty($products)) {
            $errors[] = 'Pelo menos um produto deve ser selecionado';
        }

        foreach ($products as $index => $product) {
            $prefix = "Produto " . ($index + 1);

            // Código obrigatório
            if (empty($product['codigo'])) {
                $errors[] = "{$prefix}: Código é obrigatório";
            }

            // Quantidade válida
            if (!isset($product['quantidade']) || $product['quantidade'] <= 0) {
                $errors[] = "{$prefix}: Quantidade deve ser maior que zero";
            }

            // Valor unitário válido
            if (!isset($product['valor_unitario']) || $product['valor_unitario'] <= 0) {
                $errors[] = "{$prefix}: Valor unitário deve ser maior que zero";
            }

            // NCM obrigatório
            if (empty($product['ncm'])) {
                $errors[] = "{$prefix}: NCM é obrigatório";
            }

            // Validar se produto existe no catálogo
            if (!Product::findByCode($product['codigo'])) {
                $warnings[] = "{$prefix}: Produto não encontrado no catálogo padrão";
            }
        }

        // Validar se há produtos duplicados
        $codes = array_column($products, 'codigo');
        if (count($codes) !== count(array_unique($codes))) {
            $warnings[] = 'Existem produtos duplicados na lista';
        }

        return new ValidationResult($errors, $warnings);
    }
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Baseado em produtos reais já validados no sistema
**COMPLEXIDADE:** 🔶 **BAIXA-MÉDIA** - Catálogo pré-definido simplifica desenvolvimento
**BENEFÍCIOS IDENTIFICADOS:**
- Automação completa de seleção de produtos
- Expansão automática de kits em componentes fiscais
- Cálculo automático de dimensões para transporte
- Interface intuitiva com preview em tempo real
- Consistência com NFe já emitida com sucesso

**DEPENDÊNCIAS CRÍTICAS:**
- Catálogo de produtos pré-definido baseado em dados reais
- Sistema de kits com cálculo proporcional de preços
- Interface JavaScript para seleção dinâmica
- Integração com sistema de NFe existente

**PONTOS DE ATENÇÃO:**
- Preços devem ser atualizáveis via configuração
- Sistema deve permitir produtos avulsos além dos kits
- Validação de NCM deve ser mantida atualizada
- Dimensões físicas críticas para cálculo de frete

**EVOLUÇÃO FUTURA:**
- Sistema de estoque (controle de disponibilidade)
- Precificação dinâmica baseada em custos
- Cadastro de novos produtos via interface
- Integração com sistema ERP externo