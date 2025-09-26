# PLANEJAMENTO - TÓPICO 6: MÓDULO DE TRANSPORTE

## ANÁLISE DO ESTADO ATUAL

### DADOS DE TRANSPORTE NA NFe AUTORIZADA
Na NFe 4001 emitida com sucesso:
```xml
<transp><modFrete>1</modFrete></transp>
```

**Análise:**
- ✅ **modFrete = 1** → "Por conta do destinatário" (CIF)
- ✅ **Configuração validada** pelo SEFAZ-SP
- ❌ **Campos de volume não preenchidos** (quantidade, peso, espécie)
- ❌ **Dados da transportadora ausentes** (não necessários para CIF=1)

### NECESSIDADES IDENTIFICADAS
Baseado no sistema funcional, precisamos:
1. **Alternativa padrão** funcionando (CIF=1)
2. **Modalidade CIF=0** com dados completos da transportadora
3. **Cálculo automático** de volumes baseado nos produtos
4. **Interface simplificada** para seleção de modalidade

## VIABILIDADE TÉCNICA

### MODALIDADES DE FRETE SUPORTADAS

**Modalidade 1: CIF=1 - Por conta do destinatário (PADRÃO)**
- Status: ✅ **Validado em produção**
- Implementação: Simples (sem campos adicionais)
- Uso: Cliente retira produtos na loja

**Modalidade 2: CIF=0 - Por conta do emitente**
- Sub-modalidade A: Transporte próprio
- Sub-modalidade B: Transportadora contratada

### ESTRUTURA DE DADOS PROPOSTA

```json
{
  "transporte": {
    "modalidade_frete": 1, // 0=emitente, 1=destinatario
    "transportadora": {
      "tipo": "proprio", // "proprio", "terceiros", null
      "cnpj": "12345678000195",
      "razao_social": "TRANSPORTADORA EXEMPLO LTDA",
      "inscricao_estadual": "123456789",
      "endereco": "Rua da Logística, 123",
      "cidade": "São Paulo",
      "uf": "SP",
      "veiculo": {
        "placa": "ABC1234",
        "rntrc": "12345678"
      },
      "motorista": {
        "nome": "José da Silva",
        "cpf": "12345678901"
      }
    },
    "volumes": {
      "quantidade": 4,
      "especie": "Balde",
      "marca": "MP TINTAS",
      "numeracao": "001-004",
      "peso_liquido": 29.5,
      "peso_bruto": 29.5
    },
    "valor_frete": 150.00,
    "valor_seguro": 0.00
  }
}
```

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: CÁLCULO AUTOMÁTICO DE VOLUMES

**1.1 Serviço de Cálculo de Transporte**
```php
// services/TransportCalculationService.php
class TransportCalculationService {
    public function calculateFromProducts(array $products): array {
        $totalWeight = 0;
        $totalItems = 0;
        $species = [];
        $predominantBrand = 'MP TINTAS';

        foreach ($products as $product) {
            $quantity = $product['quantidade'];
            $dimensions = $product['dimensoes'];

            // Peso total
            $totalWeight += $dimensions['peso'] * $quantity;

            // Contagem de volumes
            $totalItems += $quantity;

            // Determinar espécie predominante
            $species[] = $this->determineSpecies($dimensions);
        }

        $predominantSpecies = $this->getMostCommonSpecies($species);

        return [
            'quantidade_volumes' => $totalItems,
            'especie' => $predominantSpecies,
            'marca' => $predominantBrand,
            'numeracao' => $this->generateNumeracao($totalItems),
            'peso_liquido' => $totalWeight,
            'peso_bruto' => $totalWeight, // Assumindo igualdade para tintas líquidas
            'volume_m3' => $this->calculateVolumeM3($products)
        ];
    }

    private function determineSpecies(array $dimensions): string {
        // Baseado nas dimensões reais dos produtos
        if ($dimensions['altura'] >= 29) {
            return 'Balde'; // Balde 15L
        } elseif ($dimensions['altura'] >= 19) {
            return 'Galão'; // Galão 3L
        } else {
            return 'Quartinho'; // 600ml
        }
    }

    private function getMostCommonSpecies(array $species): string {
        $counts = array_count_values($species);
        arsort($counts);

        // Se múltiplas espécies, usar a mais representativa
        $topSpecies = array_key_first($counts);
        $secondSpecies = array_keys($counts)[1] ?? null;

        if ($secondSpecies && $counts[$topSpecies] === $counts[$secondSpecies]) {
            // Em caso de empate, priorizar ordem: Balde > Galão > Quartinho
            $priority = ['Balde' => 3, 'Galão' => 2, 'Quartinho' => 1];

            return $priority[$topSpecies] >= $priority[$secondSpecies] ? $topSpecies : $secondSpecies;
        }

        return $topSpecies;
    }

    private function generateNumeracao(int $totalItems): string {
        if ($totalItems === 1) {
            return '001';
        }

        return sprintf('001-%03d', $totalItems);
    }

    private function calculateVolumeM3(array $products): float {
        $totalVolumeCm3 = 0;

        foreach ($products as $product) {
            $quantity = $product['quantidade'];
            $dimensions = $product['dimensoes'];

            $itemVolumeCm3 = $dimensions['altura'] * $dimensions['largura'] * $dimensions['profundidade'];
            $totalVolumeCm3 += $itemVolumeCm3 * $quantity;
        }

        return $totalVolumeCm3 / 1000000; // Conversão para m³
    }
}
```

**1.2 Integração com Sistema Existente**
```php
// Atualização em emissor_simplificado.php (sistema existente)
class TransportDataUpdater {
    public function updateExistingNFeGenerator() {
        // Esta função seria integrada no emissor_simplificado.php existente

        // Após adicionar produtos, calcular dados de transporte
        $transportService = new TransportCalculationService();
        $volumeData = $transportService->calculateFromProducts($produtos);

        // Adicionar TAG volumes na NFe
        $mk->tagvol((object)[
            'item' => 1, // Sempre 1 para volume único
            'qVol' => $volumeData['quantidade_volumes'],
            'esp' => $volumeData['especie'],
            'marca' => $volumeData['marca'],
            'nVol' => $volumeData['numeracao'],
            'pesoL' => number_format($volumeData['peso_liquido'], 3, '.', ''),
            'pesoB' => number_format($volumeData['peso_bruto'], 3, '.', '')
        ]);
    }
}
```

### FASE 2: INTERFACE DE SELEÇÃO DE TRANSPORTE

**2.1 HTML da Interface**
```html
<!-- Seção de transporte no formulário de NFe -->
<div class="transport-section">
    <h3>Transporte</h3>

    <div class="freight-mode-selector">
        <div class="form-group">
            <label class="radio-group-label">Modalidade do Frete</label>
            <div class="radio-group">
                <label class="radio-option default-selected">
                    <input type="radio" name="modalidade_frete" value="1" checked>
                    <span class="radio-text">
                        <strong>Por conta do destinatário (CIF)</strong>
                        <small>Cliente retira os produtos</small>
                    </span>
                </label>

                <label class="radio-option">
                    <input type="radio" name="modalidade_frete" value="0">
                    <span class="radio-text">
                        <strong>Por conta do emitente (FOB)</strong>
                        <small>MP Tintas é responsável pelo frete</small>
                    </span>
                </label>
            </div>
        </div>
    </div>

    <!-- Dados automáticos de volume (sempre visível) -->
    <div class="volume-info">
        <h4>Informações de Volume <small>(calculado automaticamente)</small></h4>
        <div class="volume-grid">
            <div class="volume-item">
                <label>Quantidade de Volumes</label>
                <input type="number" id="quantidade_volumes" readonly class="form-control-readonly">
            </div>
            <div class="volume-item">
                <label>Espécie</label>
                <input type="text" id="especie_volumes" readonly class="form-control-readonly">
            </div>
            <div class="volume-item">
                <label>Peso Bruto (Kg)</label>
                <input type="number" id="peso_bruto" step="0.001" readonly class="form-control-readonly">
            </div>
            <div class="volume-item">
                <label>Peso Líquido (Kg)</label>
                <input type="number" id="peso_liquido" step="0.001" readonly class="form-control-readonly">
            </div>
        </div>
    </div>

    <!-- Seção de transportadora (oculta por padrão) -->
    <div id="transporter-section" class="transporter-section" style="display: none;">
        <h4>Dados da Transportadora</h4>

        <div class="transporter-type-selector">
            <div class="form-group">
                <label>Tipo de Transporte</label>
                <div class="radio-group">
                    <label class="radio-option">
                        <input type="radio" name="tipo_transportadora" value="proprio">
                        <span class="radio-text">Transporte Próprio</span>
                    </label>
                    <label class="radio-option">
                        <input type="radio" name="tipo_transportadora" value="terceiros">
                        <span class="radio-text">Transportadora Terceirizada</span>
                    </label>
                </div>
            </div>
        </div>

        <!-- Dados básicos da transportadora -->
        <div id="transporter-data" class="transporter-data" style="display: none;">
            <div class="form-row">
                <div class="form-group">
                    <label for="transportadora_cnpj">CNPJ da Transportadora *</label>
                    <input type="text" id="transportadora_cnpj" class="form-control"
                           placeholder="00.000.000/0000-00" data-mask="cnpj">
                    <div class="field-actions">
                        <button type="button" class="btn-api-search" data-target="transportadora">
                            🔍 Buscar automaticamente
                        </button>
                        <button type="button" class="btn-upload-docs">
                            📄 Carregar documentos
                        </button>
                    </div>
                </div>

                <div class="form-group">
                    <label for="transportadora_ie">Inscrição Estadual</label>
                    <input type="text" id="transportadora_ie" class="form-control">
                </div>
            </div>

            <div class="form-group">
                <label for="transportadora_razao_social">Razão Social *</label>
                <input type="text" id="transportadora_razao_social" class="form-control" required>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label for="transportadora_endereco">Endereço</label>
                    <input type="text" id="transportadora_endereco" class="form-control">
                </div>

                <div class="form-group">
                    <label for="transportadora_cidade">Cidade</label>
                    <input type="text" id="transportadora_cidade" class="form-control">
                </div>

                <div class="form-group">
                    <label for="transportadora_uf">UF</label>
                    <select id="transportadora_uf" class="form-control">
                        <option value="">Selecionar...</option>
                        <option value="SP">SP</option>
                        <option value="RJ">RJ</option>
                        <!-- Outros estados -->
                    </select>
                </div>
            </div>
        </div>

        <!-- Dados do veículo (apenas para transporte próprio ou com veículo específico) -->
        <div id="vehicle-data" class="vehicle-data" style="display: none;">
            <h5>Dados do Veículo</h5>
            <div class="form-row">
                <div class="form-group">
                    <label for="veiculo_placa">Placa</label>
                    <input type="text" id="veiculo_placa" class="form-control"
                           placeholder="ABC1234" data-mask="placa">
                </div>

                <div class="form-group">
                    <label for="veiculo_rntrc">RNTRC</label>
                    <input type="text" id="veiculo_rntrc" class="form-control">
                </div>
            </div>

            <h5>Dados do Motorista</h5>
            <div class="form-row">
                <div class="form-group">
                    <label for="motorista_nome">Nome do Motorista</label>
                    <input type="text" id="motorista_nome" class="form-control">
                </div>

                <div class="form-group">
                    <label for="motorista_cpf">CPF</label>
                    <input type="text" id="motorista_cpf" class="form-control"
                           placeholder="000.000.000-00" data-mask="cpf">
                </div>
            </div>
        </div>

        <!-- Valores do frete -->
        <div class="freight-values">
            <h5>Valores do Frete</h5>
            <div class="form-row">
                <div class="form-group">
                    <label for="valor_frete">Valor do Frete (R$)</label>
                    <input type="number" id="valor_frete" class="form-control"
                           step="0.01" min="0" value="0.00">
                </div>

                <div class="form-group">
                    <label for="valor_seguro">Valor do Seguro (R$)</label>
                    <input type="number" id="valor_seguro" class="form-control"
                           step="0.01" min="0" value="0.00">
                </div>
            </div>
        </div>
    </div>
</div>
```

**2.2 JavaScript de Controle**
```javascript
// js/transport/manager.js
class TransportManager {
    constructor() {
        this.currentMode = '1'; // Default: CIF (destinatário)
        this.transporterData = {};
        this.volumeData = {};

        this.setupEventListeners();
    }

    setupEventListeners() {
        // Modalidade de frete
        document.querySelectorAll('input[name="modalidade_frete"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.onFreightModeChange(e.target.value);
            });
        });

        // Tipo de transportadora
        document.querySelectorAll('input[name="tipo_transportadora"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.onTransporterTypeChange(e.target.value);
            });
        });

        // CNPJ da transportadora
        document.getElementById('transportadora_cnpj').addEventListener('blur', (e) => {
            if (this.isValidCNPJ(e.target.value)) {
                this.searchTransporter(e.target.value);
            }
        });

        // Upload de documentos da transportadora
        document.querySelector('.btn-upload-docs').addEventListener('click', () => {
            this.showDocumentUpload();
        });
    }

    onFreightModeChange(mode) {
        this.currentMode = mode;

        if (mode === '0') { // Por conta do emitente
            this.showTransporterSection();
        } else { // Por conta do destinatário
            this.hideTransporterSection();
        }
    }

    showTransporterSection() {
        document.getElementById('transporter-section').style.display = 'block';

        // Animar entrada
        setTimeout(() => {
            document.getElementById('transporter-section').classList.add('fade-in');
        }, 10);
    }

    hideTransporterSection() {
        const section = document.getElementById('transporter-section');
        section.classList.remove('fade-in');

        setTimeout(() => {
            section.style.display = 'none';
        }, 300);
    }

    onTransporterTypeChange(type) {
        const dataSection = document.getElementById('transporter-data');
        const vehicleSection = document.getElementById('vehicle-data');

        if (type === 'proprio') {
            // Transporte próprio - preencher dados da MP Tintas
            this.loadOwnTransportData();
            dataSection.style.display = 'block';
            vehicleSection.style.display = 'block';

        } else if (type === 'terceiros') {
            // Transportadora terceirizada
            this.clearTransporterData();
            dataSection.style.display = 'block';
            vehicleSection.style.display = 'none';
        }
    }

    async loadOwnTransportData() {
        // Carregar dados da própria MP Tintas como transportadora
        const mpData = {
            cnpj: '14.674.829/0001-84',
            razao_social: 'MP COMERCIO DE TINTAS EPOXI LTDA',
            inscricao_estadual: '118563285111',
            endereco: 'Rua Siqueira Bueno, 1326',
            cidade: 'São Paulo',
            uf: 'SP'
        };

        this.populateTransporterFields(mpData);

        // Foco no campo de placa do veículo
        document.getElementById('veiculo_placa').focus();
    }

    async searchTransporter(cnpj) {
        try {
            this.showTransporterLoading(true);

            const response = await fetch(`/api/transporters/search/${cnpj}`);
            const result = await response.json();

            if (result.success) {
                this.populateTransporterFields(result.data);
                this.showSuccess('Dados da transportadora carregados com sucesso');
            } else {
                this.showTransporterOptions(cnpj);
            }

        } catch (error) {
            this.showError('Erro ao buscar transportadora: ' + error.message);
        } finally {
            this.showTransporterLoading(false);
        }
    }

    populateTransporterFields(data) {
        const fieldsMapping = {
            'transportadora_cnpj': data.cnpj,
            'transportadora_razao_social': data.razao_social,
            'transportadora_ie': data.inscricao_estadual,
            'transportadora_endereco': data.endereco,
            'transportadora_cidade': data.cidade,
            'transportadora_uf': data.uf
        };

        Object.entries(fieldsMapping).forEach(([fieldId, value]) => {
            const field = document.getElementById(fieldId);
            if (field && value) {
                field.value = value;
                field.classList.add('auto-populated');
            }
        });
    }

    showTransporterOptions(cnpj) {
        const modal = `
            <div class="modal" id="transporter-options-modal">
                <div class="modal-content">
                    <h3>Transportadora não encontrada</h3>
                    <p>CNPJ: ${cnpj}</p>
                    <div class="modal-options">
                        <button class="btn btn-primary" onclick="transportManager.searchExternalAPI('${cnpj}')">
                            🔍 Buscar em APIs Públicas
                        </button>
                        <button class="btn btn-secondary" onclick="transportManager.showDocumentUpload()">
                            📄 Carregar Documentos
                        </button>
                        <button class="btn btn-outline" onclick="transportManager.fillManually()">
                            ✏️ Preencher Manualmente
                        </button>
                    </div>
                    <button class="btn btn-link modal-close" onclick="transportManager.closeModal()">
                        Cancelar
                    </button>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modal);
    }

    async searchExternalAPI(cnpj) {
        try {
            const response = await fetch(`/api/external/cnpj/${cnpj}`);
            const result = await response.json();

            if (result.success) {
                this.populateTransporterFields(result.data);
                this.closeModal();
                this.showSuccess('Dados obtidos via API externa');
            } else {
                throw new Error(result.error);
            }

        } catch (error) {
            this.showError('Erro na busca externa: ' + error.message);
        }
    }

    updateVolumeData(products) {
        if (!Array.isArray(products) || products.length === 0) {
            this.clearVolumeData();
            return;
        }

        // Calcular dados de volume baseado nos produtos
        fetch('/api/transport/calculate-volume', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ products: products })
        })
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                this.displayVolumeData(result.data);
            }
        })
        .catch(error => {
            console.error('Erro ao calcular dados de volume:', error);
        });
    }

    displayVolumeData(volumeData) {
        document.getElementById('quantidade_volumes').value = volumeData.quantidade_volumes;
        document.getElementById('especie_volumes').value = volumeData.especie;
        document.getElementById('peso_bruto').value = volumeData.peso_bruto.toFixed(3);
        document.getElementById('peso_liquido').value = volumeData.peso_liquido.toFixed(3);

        this.volumeData = volumeData;
    }

    clearVolumeData() {
        ['quantidade_volumes', 'especie_volumes', 'peso_bruto', 'peso_liquido'].forEach(id => {
            document.getElementById(id).value = '';
        });

        this.volumeData = {};
    }

    getTransportData() {
        const data = {
            modalidade_frete: parseInt(this.currentMode)
        };

        if (this.currentMode === '0') {
            // Incluir dados da transportadora
            data.transportadora = {
                tipo: document.querySelector('input[name="tipo_transportadora"]:checked')?.value,
                cnpj: document.getElementById('transportadora_cnpj').value,
                razao_social: document.getElementById('transportadora_razao_social').value,
                inscricao_estadual: document.getElementById('transportadora_ie').value,
                endereco: document.getElementById('transportadora_endereco').value,
                cidade: document.getElementById('transportadora_cidade').value,
                uf: document.getElementById('transportadora_uf').value
            };

            // Dados do veículo (se aplicável)
            const placa = document.getElementById('veiculo_placa').value;
            if (placa) {
                data.transportadora.veiculo = {
                    placa: placa,
                    rntrc: document.getElementById('veiculo_rntrc').value
                };

                data.transportadora.motorista = {
                    nome: document.getElementById('motorista_nome').value,
                    cpf: document.getElementById('motorista_cpf').value
                };
            }

            // Valores do frete
            data.valor_frete = parseFloat(document.getElementById('valor_frete').value) || 0;
            data.valor_seguro = parseFloat(document.getElementById('valor_seguro').value) || 0;
        }

        // Dados de volume (sempre incluir)
        data.volumes = this.volumeData;

        return data;
    }

    // Utility methods
    isValidCNPJ(cnpj) {
        const cleanCNPJ = cnpj.replace(/\D/g, '');
        return cleanCNPJ.length === 14;
    }

    showTransporterLoading(show) {
        const field = document.getElementById('transportadora_cnpj');
        if (show) {
            field.classList.add('field-loading');
        } else {
            field.classList.remove('field-loading');
        }
    }

    showSuccess(message) {
        // Implementar sistema de notificações
        console.log('SUCCESS:', message);
    }

    showError(message) {
        // Implementar sistema de notificações
        console.error('ERROR:', message);
    }
}

// Inicializar quando página carregar
document.addEventListener('DOMContentLoaded', () => {
    window.transportManager = new TransportManager();
});
```

### FASE 3: INTEGRAÇÃO COM SISTEMA DE PRODUTOS

**3.1 Listener para Mudanças de Produtos**
```javascript
// Integração com o ProductSelector existente
class ProductTransportIntegration {
    constructor(productSelector, transportManager) {
        this.productSelector = productSelector;
        this.transportManager = transportManager;

        this.setupProductEventListeners();
    }

    setupProductEventListeners() {
        // Escutar mudanças na lista de produtos
        document.addEventListener('productsUpdated', (event) => {
            this.onProductsUpdate(event.detail.products);
        });

        // Observer para mudanças na tabela de produtos
        const productsTable = document.getElementById('products-table-body');
        if (productsTable) {
            const observer = new MutationObserver(() => {
                this.updateTransportFromProducts();
            });

            observer.observe(productsTable, {
                childList: true,
                subtree: true
            });
        }
    }

    onProductsUpdate(products) {
        this.transportManager.updateVolumeData(products);
    }

    updateTransportFromProducts() {
        const products = this.productSelector.getProducts();
        this.transportManager.updateVolumeData(products);
    }
}
```

**3.2 API Endpoint para Cálculo de Volume**
```php
// api/transport/calculate-volume.php
class TransportVolumeController {
    private $calculationService;

    public function __construct() {
        $this->calculationService = new TransportCalculationService();
    }

    public function calculateVolume() {
        $input = json_decode(file_get_contents('php://input'), true);

        try {
            $products = $input['products'] ?? [];

            if (empty($products)) {
                throw new InvalidArgumentException('Lista de produtos não pode estar vazia');
            }

            $volumeData = $this->calculationService->calculateFromProducts($products);

            return $this->jsonResponse([
                'success' => true,
                'data' => $volumeData
            ]);

        } catch (Exception $e) {
            return $this->jsonError($e->getMessage());
        }
    }
}
```

### FASE 4: SISTEMA DE TRANSPORTADORAS

**4.1 Cache de Transportadoras**
```php
// models/Transporter.php
class Transporter {
    private $database;

    public function findByCNPJ(string $cnpj): ?array {
        $cnpjNumbers = preg_replace('/\D/', '', $cnpj);

        $transporter = $this->database->selectOne(
            'SELECT * FROM transporters WHERE cnpj_numbers = ?',
            [$cnpjNumbers]
        );

        return $transporter ?: null;
    }

    public function create(array $data): string {
        $transporterId = $this->generateUUID();
        $cnpjNumbers = preg_replace('/\D/', '', $data['cnpj']);

        $this->database->insert('transporters', [
            'transporter_id' => $transporterId,
            'cnpj' => $data['cnpj'],
            'cnpj_numbers' => $cnpjNumbers,
            'razao_social' => $data['razao_social'],
            'inscricao_estadual' => $data['inscricao_estadual'] ?? null,
            'endereco' => $data['endereco'] ?? null,
            'cidade' => $data['cidade'] ?? null,
            'uf' => $data['uf'] ?? null,
            'created_at' => date('c')
        ]);

        return $transporterId;
    }

    public function searchExternal(string $cnpj): array {
        // Reutilizar a mesma lógica do CNPJLookupService
        $cnpjService = new CNPJLookupService();

        try {
            $data = $cnpjService->lookupCNPJ($cnpj);

            // Salvar no cache local
            $this->create($data);

            return $data;

        } catch (Exception $e) {
            throw new TransporterNotFoundException($e->getMessage());
        }
    }
}
```

## VALIDAÇÕES E INTEGRAÇÕES

### VALIDAÇÕES OBRIGATÓRIAS

```php
// validation/TransportValidator.php
class TransportValidator {
    public function validate(array $transportData): ValidationResult {
        $errors = [];
        $warnings = [];

        $mode = $transportData['modalidade_frete'];

        if ($mode === 0) { // Por conta do emitente
            // Validar dados da transportadora
            if (empty($transportData['transportadora']['razao_social'])) {
                $errors[] = 'Razão social da transportadora é obrigatória';
            }

            if (empty($transportData['transportadora']['cnpj'])) {
                $errors[] = 'CNPJ da transportadora é obrigatório';
            } elseif (!$this->isValidCNPJ($transportData['transportadora']['cnpj'])) {
                $errors[] = 'CNPJ da transportadora é inválido';
            }

            // Validar placa do veículo (se informada)
            if (!empty($transportData['transportadora']['veiculo']['placa'])) {
                if (!$this->isValidPlate($transportData['transportadora']['veiculo']['placa'])) {
                    $errors[] = 'Placa do veículo é inválida';
                }
            }

            // Validar CPF do motorista (se informado)
            if (!empty($transportData['transportadora']['motorista']['cpf'])) {
                if (!$this->isValidCPF($transportData['transportadora']['motorista']['cpf'])) {
                    $errors[] = 'CPF do motorista é inválido';
                }
            }
        }

        // Validar dados de volume
        if (empty($transportData['volumes']['quantidade'])) {
            $warnings[] = 'Quantidade de volumes não informada';
        }

        if (empty($transportData['volumes']['peso_bruto'])) {
            $warnings[] = 'Peso bruto não informado';
        }

        return new ValidationResult($errors, $warnings);
    }
}
```

### INTEGRAÇÃO COM GERADOR DE NFe

```php
// Integração no emissor_simplificado.php existente
public function addTransportToNFe($mk, array $transportData) {
    // TAG transp
    $mk->tagtransp((object)[
        'modFrete' => $transportData['modalidade_frete']
    ]);

    // Se modalidade = 0 (por conta do emitente), adicionar dados da transportadora
    if ($transportData['modalidade_frete'] === 0 && isset($transportData['transportadora'])) {
        $transp = $transportData['transportadora'];

        $mk->tagtransporta((object)[
            'CNPJ' => preg_replace('/\D/', '', $transp['cnpj']),
            'xNome' => $transp['razao_social'],
            'IE' => $transp['inscricao_estadual'] ?? null,
            'xEnder' => $transp['endereco'] ?? null,
            'xMun' => $transp['cidade'] ?? null,
            'UF' => $transp['uf'] ?? null
        ]);

        // Dados do veículo (se informados)
        if (isset($transp['veiculo']['placa'])) {
            $mk->tagveicTransp((object)[
                'placa' => $transp['veiculo']['placa'],
                'UF' => $transp['uf'] ?? 'SP',
                'RNTRC' => $transp['veiculo']['rntrc'] ?? null
            ]);
        }

        // Dados do motorista (se informados)
        if (isset($transp['motorista']['cpf'])) {
            $mk->tagmotorista((object)[
                'xNome' => $transp['motorista']['nome'],
                'CPF' => preg_replace('/\D/', '', $transp['motorista']['cpf'])
            ]);
        }
    }

    // Dados de volume (sempre adicionar se disponível)
    if (isset($transportData['volumes']) && $transportData['volumes']['quantidade'] > 0) {
        $vol = $transportData['volumes'];

        $mk->tagvol((object)[
            'item' => 1,
            'qVol' => $vol['quantidade'],
            'esp' => $vol['especie'],
            'marca' => $vol['marca'] ?? 'MP TINTAS',
            'nVol' => $vol['numeracao'] ?? '001',
            'pesoL' => number_format($vol['peso_liquido'], 3, '.', ''),
            'pesoB' => number_format($vol['peso_bruto'], 3, '.', '')
        ]);
    }
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Modalidade padrão já validada em produção
**COMPLEXIDADE:** 🔶 **MÉDIA** - Automação de volumes + interface condicional
**BENEFÍCIOS PRINCIPAIS:**
- Modalidade CIF=1 já funcional (padrão)
- Cálculo automático de volumes baseado nos produtos
- Interface condicional (só mostra campos necessários)
- Integração com APIs públicas para busca de transportadoras
- Reutilização do sistema de IA para upload de documentos

**DEPENDÊNCIAS CRÍTICAS:**
- Sistema de produtos (para cálculo de volumes)
- APIs públicas de CNPJ (para transportadoras)
- Sistema de validação de dados fiscais
- Integração com gerador de NFe existente

**INTEGRAÇÃO COM SISTEMA EXISTENTE:**
- Extensão do `emissor_simplificado.php` atual
- Reutilização das validações já implementadas
- Compatibilidade com estrutura XML NFe 4.00
- Manutenção da funcionalidade atual (CIF=1)

**EVOLUÇÃO INCREMENTAL:**
1. **Fase Básica:** Cálculo automático de volumes (melhora NFe atual)
2. **Fase Intermediária:** Interface de seleção de modalidade
3. **Fase Avançada:** Integração completa com transportadoras terceirizadas
4. **Fase Premium:** Cotação automática de fretes via APIs