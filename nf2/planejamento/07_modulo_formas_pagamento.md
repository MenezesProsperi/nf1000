# PLANEJAMENTO - TÓPICO 7: MÓDULO DE FORMAS DE PAGAMENTO

## ANÁLISE DO ESTADO ATUAL

### DADOS DE PAGAMENTO NA NFe AUTORIZADA
Na NFe 4001 emitida com sucesso encontramos:
```xml
<cobr>
  <fat>
    <nFat>4001</nFat>
    <vOrig>4232.00</vOrig>
    <vDesc>0.00</vDesc>
    <vLiq>4232.00</vLiq>
  </fat>
  <dup>
    <nDup>001</nDup>
    <dVenc>2025-10-22</dVenc>
    <vDup>4232.00</vDup>
  </dup>
</cobr>
<pag>
  <detPag>
    <indPag>1</indPag>
    <tPag>15</tPag>
    <vPag>4232.00</vPag>
  </detPag>
  <vTroco>0.00</vTroco>
</pag>
```

**Análise dos Dados Validados:**
- ✅ **tPag = 15** → "Boleto Bancário" (validado pelo SEFAZ)
- ✅ **indPag = 1** → "À prazo" (28 dias úteis)
- ✅ **vPag = 4232.00** → Valor total da NF
- ✅ **Vencimento**: 2025-10-22 (28 dias após emissão)
- ✅ **Estrutura completa** com fatura + duplicata + pagamento

### NECESSIDADES IDENTIFICADAS
1. **Interface para seleção** das 3 modalidades (À Vista, Cartão, Boleto)
2. **Cálculo automático** de parcelas e vencimentos
3. **Validação fiscal** dos códigos de pagamento
4. **Integração** com sistema de cobrança existente

## VIABILIDADE TÉCNICA

### CÓDIGOS FISCAIS OBRIGATÓRIOS NFe 4.00

**Formas de Pagamento Suportadas:**
```php
const PAYMENT_TYPES = [
    '01' => 'Dinheiro',
    '03' => 'Cartão de Crédito',
    '15' => 'Boleto Bancário',
    '16' => 'Depósito Bancário',
    '17' => 'PIX',
    '99' => 'Outros'
];

const PAYMENT_INDICATORS = [
    0 => 'À vista',
    1 => 'À prazo'
];
```

### ESTRUTURA DE DADOS PROPOSTA

```json
{
  "pagamento": {
    "forma": "boleto", // "avista", "cartao_credito", "boleto"
    "codigo_fiscal": "15",
    "indicador_pagamento": 1, // 0=vista, 1=prazo
    "valor_total": 4232.00,
    "desconto": {
      "tipo": "percentual", // "percentual", "valor_fixo"
      "valor": 0,
      "aplicado": 0.00
    },
    "parcelas": [
      {
        "numero": 1,
        "valor": 4232.00,
        "data_vencimento": "2025-10-22",
        "tipo": "15"
      }
    ],
    "configuracao": {
      "prazo_primeiro_vencimento": 28,
      "intervalo_parcelas": 30,
      "max_parcelas": 10
    }
  },
  "cobranca": {
    "numero_fatura": "4001",
    "valor_original": 4232.00,
    "valor_desconto": 0.00,
    "valor_liquido": 4232.00,
    "duplicatas": [
      {
        "numero": "001",
        "valor": 4232.00,
        "vencimento": "2025-10-22"
      }
    ]
  }
}
```

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: SERVIÇO DE CÁLCULO DE PAGAMENTOS

**1.1 Classe de Cálculo de Parcelas**
```php
// services/PaymentCalculationService.php
class PaymentCalculationService {
    private const MAX_INSTALLMENTS = 10;
    private const DEFAULT_INSTALLMENT_INTERVAL = 30; // dias

    public function calculateInstallments(
        float $totalValue,
        int $installments,
        string $paymentType,
        array $options = []
    ): array {
        $this->validateInstallmentRequest($totalValue, $installments, $paymentType);

        $installmentValue = $this->calculateInstallmentValue($totalValue, $installments);
        $adjustedInstallments = $this->adjustLastInstallment($installmentValue, $installments, $totalValue);

        $firstDueDate = $this->calculateFirstDueDate($paymentType, $options);
        $interval = $options['interval_days'] ?? self::DEFAULT_INSTALLMENT_INTERVAL;

        $dueDates = $this->generateDueDates($firstDueDate, $installments, $interval);

        return [
            'installments' => $this->buildInstallmentsArray(
                $adjustedInstallments,
                $dueDates,
                $paymentType
            ),
            'summary' => [
                'total_value' => $totalValue,
                'installment_count' => $installments,
                'payment_type' => $paymentType,
                'first_due_date' => $firstDueDate,
                'last_due_date' => end($dueDates)
            ]
        ];
    }

    private function calculateInstallmentValue(float $totalValue, int $installments): float {
        return round($totalValue / $installments, 2);
    }

    private function adjustLastInstallment(float $installmentValue, int $installments, float $totalValue): array {
        $values = array_fill(0, $installments, $installmentValue);

        // Ajustar última parcela para compensar arredondamentos
        $calculatedTotal = $installmentValue * $installments;
        $difference = round($totalValue - $calculatedTotal, 2);

        if ($difference != 0) {
            $values[$installments - 1] += $difference;
        }

        return $values;
    }

    private function calculateFirstDueDate(string $paymentType, array $options): string {
        $baseDate = new DateTime();

        $daysToAdd = match($paymentType) {
            'avista' => 0,
            'cartao_credito' => $options['days_to_first'] ?? 30,
            'boleto' => $options['days_to_first'] ?? 28, // Como na NFe real
            default => 30
        };

        if ($daysToAdd > 0) {
            // Calcular dias úteis
            $baseDate = $this->addBusinessDays($baseDate, $daysToAdd);
        }

        return $baseDate->format('Y-m-d');
    }

    private function addBusinessDays(DateTime $date, int $days): DateTime {
        $addedDays = 0;
        $currentDate = clone $date;

        while ($addedDays < $days) {
            $currentDate->modify('+1 day');

            // Verificar se não é fim de semana
            if ($currentDate->format('N') <= 5) { // 1-5 = Segunda-Sexta
                $addedDays++;
            }
        }

        return $currentDate;
    }

    private function generateDueDates(string $firstDate, int $installments, int $interval): array {
        $dates = [];
        $currentDate = new DateTime($firstDate);

        for ($i = 0; $i < $installments; $i++) {
            $dates[] = $currentDate->format('Y-m-d');

            if ($i < $installments - 1) { // Não adicionar para a última parcela
                $currentDate = $this->addBusinessDays($currentDate, $interval);
            }
        }

        return $dates;
    }

    private function buildInstallmentsArray(array $values, array $dates, string $paymentType): array {
        $installments = [];
        $fiscalCode = $this->getFiscalCode($paymentType);

        foreach ($values as $index => $value) {
            $installments[] = [
                'numero' => $index + 1,
                'valor' => $value,
                'data_vencimento' => $dates[$index],
                'codigo_fiscal' => $fiscalCode,
                'forma_pagamento' => $paymentType
            ];
        }

        return $installments;
    }

    private function getFiscalCode(string $paymentType): string {
        return match($paymentType) {
            'avista' => '01', // Dinheiro
            'cartao_credito' => '03', // Cartão de Crédito
            'boleto' => '15', // Boleto Bancário
            default => '99' // Outros
        };
    }

    public function calculateWithDiscount(float $totalValue, float $discountPercent): array {
        $discountAmount = round($totalValue * ($discountPercent / 100), 2);
        $finalValue = $totalValue - $discountAmount;

        return [
            'original_value' => $totalValue,
            'discount_percent' => $discountPercent,
            'discount_amount' => $discountAmount,
            'final_value' => $finalValue
        ];
    }

    private function validateInstallmentRequest(float $totalValue, int $installments, string $paymentType): void {
        if ($totalValue <= 0) {
            throw new InvalidArgumentException('Valor total deve ser maior que zero');
        }

        if ($installments < 1 || $installments > self::MAX_INSTALLMENTS) {
            throw new InvalidArgumentException('Número de parcelas deve ser entre 1 e ' . self::MAX_INSTALLMENTS);
        }

        if ($paymentType === 'avista' && $installments > 1) {
            throw new InvalidArgumentException('Pagamento à vista não pode ter parcelas');
        }
    }
}
```

**1.2 Gerador de Estruturas de Cobrança**
```php
// services/BillingStructureService.php
class BillingStructureService {
    public function generateBillingData(array $installments, string $invoiceNumber): array {
        $totalValue = array_sum(array_column($installments, 'valor'));

        // Estrutura da fatura
        $billing = [
            'fatura' => [
                'numero' => $invoiceNumber,
                'valor_original' => $totalValue,
                'valor_desconto' => 0.00,
                'valor_liquido' => $totalValue
            ],
            'duplicatas' => [],
            'pagamentos' => []
        ];

        // Gerar duplicatas
        foreach ($installments as $installment) {
            $billing['duplicatas'][] = [
                'numero' => sprintf('%03d', $installment['numero']),
                'valor' => $installment['valor'],
                'vencimento' => $installment['data_vencimento']
            ];

            $billing['pagamentos'][] = [
                'indicador' => $installment['numero'] == 1 && count($installments) == 1 ? 0 : 1, // 0=vista, 1=prazo
                'tipo' => $installment['codigo_fiscal'],
                'valor' => $installment['valor']
            ];
        }

        return $billing;
    }

    public function generateNFePaymentTags(array $billingData): array {
        $nfeTags = [];

        // TAG cobr (cobrança)
        $nfeTags['cobr'] = [
            'fat' => [
                'nFat' => $billingData['fatura']['numero'],
                'vOrig' => number_format($billingData['fatura']['valor_original'], 2, '.', ''),
                'vDesc' => number_format($billingData['fatura']['valor_desconto'], 2, '.', ''),
                'vLiq' => number_format($billingData['fatura']['valor_liquido'], 2, '.', '')
            ],
            'dup' => []
        ];

        // Duplicatas
        foreach ($billingData['duplicatas'] as $dup) {
            $nfeTags['cobr']['dup'][] = [
                'nDup' => $dup['numero'],
                'dVenc' => $dup['vencimento'],
                'vDup' => number_format($dup['valor'], 2, '.', '')
            ];
        }

        // TAG pag (pagamento)
        $nfeTags['pag'] = [
            'detPag' => [],
            'vTroco' => '0.00'
        ];

        foreach ($billingData['pagamentos'] as $pag) {
            $nfeTags['pag']['detPag'][] = [
                'indPag' => $pag['indicador'],
                'tPag' => $pag['tipo'],
                'vPag' => number_format($pag['valor'], 2, '.', '')
            ];
        }

        return $nfeTags;
    }
}
```

### FASE 2: INTERFACE DE SELEÇÃO DE PAGAMENTO

**2.1 HTML da Interface**
```html
<!-- Seção de pagamento no formulário de NFe -->
<div class="payment-section">
    <h3>Forma de Pagamento</h3>

    <!-- Seletor de forma de pagamento -->
    <div class="payment-type-selector">
        <div class="form-group">
            <label class="radio-group-label">Selecione a forma de pagamento</label>
            <div class="radio-group">
                <label class="radio-option">
                    <input type="radio" name="forma_pagamento" value="avista">
                    <span class="radio-text">
                        <strong>💵 À Vista</strong>
                        <small>Pagamento imediato com desconto opcional</small>
                    </span>
                </label>

                <label class="radio-option">
                    <input type="radio" name="forma_pagamento" value="cartao_credito">
                    <span class="radio-text">
                        <strong>💳 Cartão de Crédito</strong>
                        <small>Parcelado em até 10x</small>
                    </span>
                </label>

                <label class="radio-option selected">
                    <input type="radio" name="forma_pagamento" value="boleto" checked>
                    <span class="radio-text">
                        <strong>📄 Boleto Bancário</strong>
                        <small>Parcelado em até 10x (padrão: 28 dias)</small>
                    </span>
                </label>
            </div>
        </div>
    </div>

    <!-- Configuração À Vista -->
    <div id="payment-avista" class="payment-config" style="display: none;">
        <h4>Pagamento À Vista</h4>
        <div class="form-row">
            <div class="form-group">
                <label for="discount-percent">Desconto (%)</label>
                <input type="number" id="discount-percent" class="form-control"
                       min="0" max="50" step="0.01" value="0">
            </div>
            <div class="form-group">
                <label>Valor com Desconto</label>
                <input type="text" id="final-value-display" class="form-control-readonly" readonly>
            </div>
        </div>
    </div>

    <!-- Configuração Cartão de Crédito -->
    <div id="payment-cartao" class="payment-config" style="display: none;">
        <h4>Cartão de Crédito</h4>
        <div class="form-row">
            <div class="form-group">
                <label for="cartao-parcelas">Número de Parcelas</label>
                <div class="installment-selector">
                    <input type="range" id="cartao-parcelas" min="1" max="10" value="1"
                           class="form-range" oninput="updateInstallmentDisplay('cartao', this.value)">
                    <div class="range-labels">
                        <span>1x</span>
                        <span>10x</span>
                    </div>
                    <div class="current-value">
                        <strong id="cartao-parcelas-display">1x</strong>
                    </div>
                </div>
            </div>
        </div>
        <div id="cartao-installments-preview" class="installments-preview">
            <!-- Preview das parcelas será inserido aqui -->
        </div>
    </div>

    <!-- Configuração Boleto -->
    <div id="payment-boleto" class="payment-config" style="display: block;">
        <h4>Boleto Bancário</h4>
        <div class="form-row">
            <div class="form-group">
                <label for="boleto-parcelas">Número de Parcelas</label>
                <select id="boleto-parcelas" class="form-control">
                    <option value="1" selected>1x (À vista)</option>
                    <option value="2">2x</option>
                    <option value="3">3x</option>
                    <option value="4">4x</option>
                    <option value="5">5x</option>
                    <option value="6">6x</option>
                    <option value="7">7x</option>
                    <option value="8">8x</option>
                    <option value="9">9x</option>
                    <option value="10">10x</option>
                </select>
            </div>

            <div class="form-group">
                <label for="primeiro-vencimento">Data do Primeiro Vencimento</label>
                <input type="date" id="primeiro-vencimento" class="form-control">
            </div>

            <div class="form-group">
                <label for="intervalo-parcelas">Intervalo entre Parcelas (dias)</label>
                <input type="number" id="intervalo-parcelas" class="form-control"
                       min="15" max="90" value="30">
            </div>
        </div>
        <div id="boleto-installments-preview" class="installments-preview">
            <!-- Preview das parcelas será inserido aqui -->
        </div>
    </div>

    <!-- Resumo do Pagamento -->
    <div class="payment-summary">
        <h4>Resumo do Pagamento</h4>
        <div class="summary-grid">
            <div class="summary-item">
                <span class="label">Valor Total:</span>
                <span class="value" id="payment-total">R$ 0,00</span>
            </div>
            <div class="summary-item">
                <span class="label">Forma:</span>
                <span class="value" id="payment-method">Boleto Bancário</span>
            </div>
            <div class="summary-item">
                <span class="label">Parcelas:</span>
                <span class="value" id="payment-installments">1x</span>
            </div>
            <div class="summary-item">
                <span class="label">Primeiro Vencimento:</span>
                <span class="value" id="payment-first-due">-</span>
            </div>
        </div>
    </div>
</div>
```

**2.2 JavaScript de Controle**
```javascript
// js/payment/manager.js
class PaymentManager {
    constructor() {
        this.currentPaymentType = 'boleto';
        this.totalValue = 0;
        this.currentInstallments = [];
        this.paymentData = {};

        this.setupEventListeners();
        this.initializeDefaultDate();
    }

    setupEventListeners() {
        // Seleção de forma de pagamento
        document.querySelectorAll('input[name="forma_pagamento"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.onPaymentTypeChange(e.target.value);
            });
        });

        // Desconto à vista
        document.getElementById('discount-percent').addEventListener('input', (e) => {
            this.calculateDiscount(parseFloat(e.target.value) || 0);
        });

        // Parcelas cartão
        document.getElementById('cartao-parcelas').addEventListener('input', (e) => {
            this.updateCartaoInstallments(parseInt(e.target.value));
        });

        // Configuração boleto
        ['boleto-parcelas', 'primeiro-vencimento', 'intervalo-parcelas'].forEach(id => {
            document.getElementById(id).addEventListener('change', () => {
                this.updateBoletoInstallments();
            });
        });
    }

    initializeDefaultDate() {
        // Configurar data padrão (28 dias úteis a partir de hoje)
        const today = new Date();
        const defaultDate = this.addBusinessDays(today, 28);
        document.getElementById('primeiro-vencimento').value = defaultDate.toISOString().split('T')[0];
    }

    onPaymentTypeChange(paymentType) {
        // Ocultar todas as configurações
        document.querySelectorAll('.payment-config').forEach(config => {
            config.style.display = 'none';
        });

        // Mostrar configuração selecionada
        const targetConfig = document.getElementById(`payment-${paymentType}`);
        if (targetConfig) {
            targetConfig.style.display = 'block';
            targetConfig.classList.add('fade-in');
        }

        this.currentPaymentType = paymentType;
        this.updatePaymentCalculation();
        this.updatePaymentSummary();
    }

    async updatePaymentCalculation() {
        if (this.totalValue <= 0) return;

        const installments = this.getInstallmentCount();
        const options = this.getPaymentOptions();

        try {
            const response = await fetch('/api/payment/calculate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    total_value: this.totalValue,
                    payment_type: this.currentPaymentType,
                    installments: installments,
                    options: options
                })
            });

            const result = await response.json();

            if (result.success) {
                this.currentInstallments = result.data.installments;
                this.displayInstallmentPreview();
                this.updatePaymentSummary();
            } else {
                this.showError('Erro no cálculo: ' + result.error);
            }

        } catch (error) {
            this.showError('Erro de comunicação: ' + error.message);
        }
    }

    getInstallmentCount() {
        switch (this.currentPaymentType) {
            case 'avista':
                return 1;
            case 'cartao_credito':
                return parseInt(document.getElementById('cartao-parcelas').value);
            case 'boleto':
                return parseInt(document.getElementById('boleto-parcelas').value);
            default:
                return 1;
        }
    }

    getPaymentOptions() {
        const options = {};

        if (this.currentPaymentType === 'avista') {
            const discountPercent = parseFloat(document.getElementById('discount-percent').value) || 0;
            options.discount_percent = discountPercent;

        } else if (this.currentPaymentType === 'boleto') {
            const firstDue = document.getElementById('primeiro-vencimento').value;
            const interval = parseInt(document.getElementById('intervalo-parcelas').value);

            if (firstDue) {
                const daysToFirst = this.calculateDaysToDate(new Date(), new Date(firstDue));
                options.days_to_first = daysToFirst;
            }

            options.interval_days = interval;
        }

        return options;
    }

    displayInstallmentPreview() {
        const containerId = `${this.currentPaymentType}-installments-preview`;
        const container = document.getElementById(containerId);

        if (!container || this.currentInstallments.length === 0) return;

        if (this.currentInstallments.length === 1) {
            // Pagamento único
            const installment = this.currentInstallments[0];
            container.innerHTML = `
                <div class="single-installment">
                    <div class="installment-value">
                        <strong>${this.formatCurrency(installment.valor)}</strong>
                    </div>
                    <div class="installment-due">
                        Vencimento: ${this.formatDate(installment.data_vencimento)}
                    </div>
                </div>
            `;

        } else {
            // Múltiplas parcelas
            container.innerHTML = `
                <div class="installments-list">
                    <h5>Parcelas (${this.currentInstallments.length}x):</h5>
                    <div class="installments-grid">
                        ${this.currentInstallments.map((inst, index) => `
                            <div class="installment-item">
                                <span class="installment-number">${index + 1}ª</span>
                                <span class="installment-value">${this.formatCurrency(inst.valor)}</span>
                                <span class="installment-date">${this.formatDate(inst.data_vencimento)}</span>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        container.style.display = 'block';
    }

    calculateDiscount(discountPercent) {
        if (this.totalValue <= 0) return;

        const discountAmount = this.totalValue * (discountPercent / 100);
        const finalValue = this.totalValue - discountAmount;

        document.getElementById('final-value-display').value = this.formatCurrency(finalValue);

        // Recalcular pagamento com novo valor
        this.updatePaymentCalculation();
    }

    updateCartaoInstallments(installments) {
        document.getElementById('cartao-parcelas-display').textContent = `${installments}x`;
        this.updatePaymentCalculation();
    }

    updateBoletoInstallments() {
        this.updatePaymentCalculation();
    }

    updatePaymentSummary() {
        const methodNames = {
            'avista': 'À Vista',
            'cartao_credito': 'Cartão de Crédito',
            'boleto': 'Boleto Bancário'
        };

        document.getElementById('payment-total').textContent = this.formatCurrency(this.totalValue);
        document.getElementById('payment-method').textContent = methodNames[this.currentPaymentType];
        document.getElementById('payment-installments').textContent = `${this.currentInstallments.length}x`;

        if (this.currentInstallments.length > 0) {
            const firstDue = this.currentInstallments[0].data_vencimento;
            document.getElementById('payment-first-due').textContent = this.formatDate(firstDue);
        }
    }

    setTotalValue(value) {
        this.totalValue = value;
        this.updatePaymentCalculation();
    }

    getPaymentData() {
        return {
            forma_pagamento: this.currentPaymentType,
            valor_total: this.totalValue,
            parcelas: this.currentInstallments,
            configuracao: this.getPaymentOptions()
        };
    }

    // Utility methods
    formatCurrency(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    }

    formatDate(dateString) {
        return new Date(dateString + 'T00:00:00').toLocaleDateString('pt-BR');
    }

    addBusinessDays(date, days) {
        const result = new Date(date);
        let addedDays = 0;

        while (addedDays < days) {
            result.setDate(result.getDate() + 1);
            if (result.getDay() !== 0 && result.getDay() !== 6) { // Não é domingo (0) nem sábado (6)
                addedDays++;
            }
        }

        return result;
    }

    calculateDaysToDate(fromDate, toDate) {
        const diffTime = toDate.getTime() - fromDate.getTime();
        return Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    }

    showError(message) {
        console.error('Payment Error:', message);
        // Implementar sistema de notificações
    }
}

// Funções globais para controles
function updateInstallmentDisplay(type, value) {
    if (window.paymentManager) {
        window.paymentManager.updateCartaoInstallments(parseInt(value));
    }
}

// Inicializar quando página carregar
document.addEventListener('DOMContentLoaded', () => {
    window.paymentManager = new PaymentManager();
});
```

### FASE 3: INTEGRAÇÃO COM SISTEMA DE NFe

**3.1 API Endpoint para Cálculos**
```php
// api/payment/calculate.php
class PaymentCalculationController {
    private $calculationService;
    private $billingService;

    public function __construct() {
        $this->calculationService = new PaymentCalculationService();
        $this->billingService = new BillingStructureService();
    }

    public function calculate() {
        $input = json_decode(file_get_contents('php://input'), true);

        try {
            $totalValue = $input['total_value'];
            $paymentType = $input['payment_type'];
            $installments = $input['installments'] ?? 1;
            $options = $input['options'] ?? [];

            // Aplicar desconto se for à vista
            if ($paymentType === 'avista' && isset($options['discount_percent'])) {
                $discountCalc = $this->calculationService->calculateWithDiscount(
                    $totalValue,
                    $options['discount_percent']
                );
                $totalValue = $discountCalc['final_value'];
                $options['discount_applied'] = $discountCalc;
            }

            // Calcular parcelas
            $calculation = $this->calculationService->calculateInstallments(
                $totalValue,
                $installments,
                $paymentType,
                $options
            );

            return $this->jsonResponse([
                'success' => true,
                'data' => $calculation
            ]);

        } catch (Exception $e) {
            return $this->jsonError($e->getMessage());
        }
    }

    public function generateNFeTags() {
        $input = json_decode(file_get_contents('php://input'), true);

        try {
            $paymentData = $input['payment_data'];
            $invoiceNumber = $input['invoice_number'];

            $billingData = $this->billingService->generateBillingData(
                $paymentData['parcelas'],
                $invoiceNumber
            );

            $nfeTags = $this->billingService->generateNFePaymentTags($billingData);

            return $this->jsonResponse([
                'success' => true,
                'data' => [
                    'billing_data' => $billingData,
                    'nfe_tags' => $nfeTags
                ]
            ]);

        } catch (Exception $e) {
            return $this->jsonError($e->getMessage());
        }
    }
}
```

**3.2 Integração com Emissor de NFe**
```php
// Integração no emissor_simplificado.php existente
public function addPaymentToNFe($mk, array $paymentData, string $invoiceNumber) {
    $billingService = new BillingStructureService();

    // Gerar dados de cobrança
    $billingData = $billingService->generateBillingData(
        $paymentData['parcelas'],
        $invoiceNumber
    );

    $nfeTags = $billingService->generateNFePaymentTags($billingData);

    // TAG cobr (cobrança/fatura)
    $mk->tagfat((object)[
        'nFat' => $nfeTags['cobr']['fat']['nFat'],
        'vOrig' => $nfeTags['cobr']['fat']['vOrig'],
        'vDesc' => $nfeTags['cobr']['fat']['vDesc'],
        'vLiq' => $nfeTags['cobr']['fat']['vLiq']
    ]);

    // TAG dup (duplicatas)
    foreach ($nfeTags['cobr']['dup'] as $dup) {
        $mk->tagdup((object)[
            'nDup' => $dup['nDup'],
            'dVenc' => $dup['dVenc'],
            'vDup' => $dup['vDup']
        ]);
    }

    // TAG pag (formas de pagamento)
    $mk->tagpag((object)[
        'vTroco' => $nfeTags['pag']['vTroco']
    ]);

    // TAG detPag (detalhamento dos pagamentos)
    foreach ($nfeTags['pag']['detPag'] as $detPag) {
        $mk->tagdetPag((object)[
            'indPag' => $detPag['indPag'],
            'tPag' => $detPag['tPag'],
            'vPag' => $detPag['vPag']
        ]);
    }
}
```

### FASE 4: VALIDAÇÕES E REGRAS FISCAIS

**4.1 Validador de Pagamentos**
```php
// validation/PaymentValidator.php
class PaymentValidator {
    public function validate(array $paymentData, float $invoiceTotal): ValidationResult {
        $errors = [];
        $warnings = [];

        // Valor total das parcelas deve ser igual ao valor da NF
        $totalParcelas = array_sum(array_column($paymentData['parcelas'], 'valor'));
        if (abs($totalParcelas - $invoiceTotal) > 0.01) {
            $errors[] = 'Valor total das parcelas não confere com o valor da NFe';
        }

        // Validar cada parcela
        foreach ($paymentData['parcelas'] as $index => $parcela) {
            $prefix = "Parcela " . ($index + 1);

            if ($parcela['valor'] <= 0) {
                $errors[] = "{$prefix}: Valor deve ser maior que zero";
            }

            if (empty($parcela['data_vencimento'])) {
                $errors[] = "{$prefix}: Data de vencimento é obrigatória";
            } elseif (strtotime($parcela['data_vencimento']) < strtotime('today')) {
                $warnings[] = "{$prefix}: Data de vencimento é retroativa";
            }

            if (empty($parcela['codigo_fiscal'])) {
                $errors[] = "{$prefix}: Código fiscal é obrigatório";
            }
        }

        // Validar forma de pagamento
        if (empty($paymentData['forma_pagamento'])) {
            $errors[] = 'Forma de pagamento é obrigatória';
        }

        // Validações específicas por tipo
        if ($paymentData['forma_pagamento'] === 'avista' && count($paymentData['parcelas']) > 1) {
            $errors[] = 'Pagamento à vista não pode ter múltiplas parcelas';
        }

        return new ValidationResult($errors, $warnings);
    }
}
```

## INTEGRAÇÃO COM PRODUTOS E TOTAL

**Listener para Mudanças no Total:**
```javascript
class ProductPaymentIntegration {
    constructor(productSelector, paymentManager) {
        this.productSelector = productSelector;
        this.paymentManager = paymentManager;

        this.setupIntegration();
    }

    setupIntegration() {
        // Escutar mudanças na lista de produtos
        document.addEventListener('productsUpdated', (event) => {
            const total = this.calculateTotal(event.detail.products);
            this.paymentManager.setTotalValue(total);
        });

        // Observer para mudanças na tabela
        const totalElement = document.getElementById('total-value');
        if (totalElement) {
            const observer = new MutationObserver(() => {
                const totalText = totalElement.textContent.replace(/[^\d,]/g, '').replace(',', '.');
                const totalValue = parseFloat(totalText) || 0;
                this.paymentManager.setTotalValue(totalValue);
            });

            observer.observe(totalElement, { childList: true, characterData: true, subtree: true });
        }
    }

    calculateTotal(products) {
        return products.reduce((sum, product) => sum + product.valor_total, 0);
    }
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Estrutura de pagamento já validada em produção
**COMPLEXIDADE:** 🔶 **MÉDIA** - Cálculos automáticos + validações fiscais
**BENEFÍCIOS PRINCIPAIS:**
- Estrutura de cobrança já validada (boleto 28 dias)
- Cálculo automático de parcelas e vencimentos
- Interface intuitiva com preview em tempo real
- Múltiplas formas de pagamento (À Vista, Cartão, Boleto)
- Integração perfeita com sistema NFe existente

**DEPENDÊNCIAS CRÍTICAS:**
- Validação de códigos fiscais NFe 4.00
- Cálculo correto de dias úteis
- Sincronização com valor total dos produtos
- Geração adequada de tags XML para NFe

**FUNCIONALIDADES IMPLEMENTADAS:**
1. **Boleto Bancário** (padrão validado) - 1 a 10 parcelas
2. **À Vista** com desconto opcional
3. **Cartão de Crédito** parcelado
4. **Cálculo automático** de vencimentos em dias úteis
5. **Preview em tempo real** das parcelas
6. **Integração completa** com emissor NFe

**EVOLUÇÃO FUTURA:**
- PIX (código 17) como nova forma de pagamento
- Integração com gateway de pagamento
- Geração automática de boletos
- Controle de inadimplência por cliente