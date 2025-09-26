# PLANEJAMENTO - TÓPICO 9: MÓDULO DE CONSULTA HISTÓRICA DE NOTAS FISCAIS

## ANÁLISE DO ESTADO ATUAL

### NFe REAL EM PRODUÇÃO
- ✅ **NFe 4001 autorizada** (chave: 35250914674829000184550010000040011198584543)
- ✅ **Valor: R$ 4.232,00** validado
- ✅ **Cliente: DMB Construções** identificado
- ✅ **Data: 24/09/2025** registrada
- ✅ **Status: Autorizada** (protocolo: 135252818109157)

### ESTRUTURA DE DADOS EXISTENTE
```
/storage/clients/47152982000109/fiscal_documents/4001/
├── nfe_PRODUCAO_assinado.xml
├── resposta_PRODUCAO_real.xml
├── nfeProc_correto.xml
└── NFe_4001_autorizada.pdf
```

## VIABILIDADE TÉCNICA

### ESTRUTURA DE DADOS PARA CONSULTA

**Database Schema para Consultas Rápidas:**
```sql
CREATE TABLE invoices (
    invoice_id TEXT PRIMARY KEY,
    numero INTEGER NOT NULL,
    serie INTEGER DEFAULT 1,
    chave TEXT UNIQUE NOT NULL,
    client_id TEXT NOT NULL,
    client_cnpj TEXT NOT NULL,
    client_razao_social TEXT NOT NULL,
    valor_total DECIMAL(15,2) NOT NULL,
    data_emissao DATETIME NOT NULL,
    status TEXT NOT NULL, -- 'autorizada', 'cancelada', 'rejeitada'
    protocolo TEXT,
    cfop INTEGER,
    natureza_operacao TEXT,
    created_at DATETIME NOT NULL,
    FOREIGN KEY (client_id) REFERENCES clients(client_id)
);

CREATE INDEX idx_invoices_numero ON invoices(numero);
CREATE INDEX idx_invoices_chave ON invoices(chave);
CREATE INDEX idx_invoices_client ON invoices(client_id);
CREATE INDEX idx_invoices_data ON invoices(data_emissao);
CREATE INDEX idx_invoices_status ON invoices(status);
CREATE INDEX idx_invoices_valor ON invoices(valor_total);
CREATE INDEX idx_invoices_search ON invoices(client_razao_social, numero, data_emissao);
```

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: SISTEMA DE INDEXAÇÃO

**1.1 Serviço de Indexação**
```php
// services/InvoiceIndexingService.php
class InvoiceIndexingService {
    public function indexExistingInvoice(): void {
        // Indexar a NFe 4001 existente
        $invoiceData = [
            'invoice_id' => $this->generateUUID(),
            'numero' => 4001,
            'serie' => 1,
            'chave' => '35250914674829000184550010000040011198584543',
            'client_id' => $this->getClientIdByCNPJ('47152982000109'),
            'client_cnpj' => '47.152.982/0001-09',
            'client_razao_social' => 'DMB Construções Ltda EPP',
            'valor_total' => 4232.00,
            'data_emissao' => '2025-09-24 14:48:51',
            'status' => 'autorizada',
            'protocolo' => '135252818109157',
            'cfop' => 5405,
            'natureza_operacao' => 'Venda de mercadoria adquirida ou recebida de terceiros',
            'created_at' => '2025-09-24 14:48:52'
        ];

        $this->database->insert('invoices', $invoiceData);
    }

    public function indexNewInvoice(string $xmlContent, string $sefazResponse): string {
        $invoiceData = $this->extractInvoiceData($xmlContent, $sefazResponse);
        $invoiceId = $this->generateUUID();

        $invoiceData['invoice_id'] = $invoiceId;
        $invoiceData['created_at'] = date('c');

        $this->database->insert('invoices', $invoiceData);

        return $invoiceId;
    }
}
```

### FASE 2: INTERFACE DE CONSULTA

**2.1 Página de Consulta HTML**
```html
<!-- pages/invoices/history.html -->
<div class="invoices-history-page">
    <div class="page-header">
        <h1>Consulta de Notas Fiscais</h1>
        <div class="header-actions">
            <button class="btn btn-primary" onclick="window.location.href='/nfe/new'">
                📄 Nova NFe
            </button>
            <button class="btn btn-secondary" onclick="exportInvoices()">
                📊 Exportar
            </button>
        </div>
    </div>

    <!-- Filtros Avançados -->
    <div class="search-panel">
        <form id="invoice-search-form" class="search-form">
            <div class="search-grid">
                <div class="form-group">
                    <label for="search-global">Busca Geral</label>
                    <input type="text" id="search-global" placeholder="Número, Cliente, Chave NFe...">
                </div>

                <div class="form-group">
                    <label for="search-period">Período</label>
                    <select id="search-period">
                        <option value="">Selecionar período</option>
                        <option value="hoje">Hoje</option>
                        <option value="semana">Esta Semana</option>
                        <option value="mes">Este Mês</option>
                        <option value="custom">Personalizado</option>
                    </select>
                </div>

                <div class="form-group" id="custom-date-range" style="display: none;">
                    <label>Data Inicial/Final</label>
                    <div class="date-range">
                        <input type="date" id="date-from">
                        <input type="date" id="date-to">
                    </div>
                </div>

                <div class="form-group">
                    <label for="search-status">Status</label>
                    <select id="search-status">
                        <option value="">Todos</option>
                        <option value="autorizada">Autorizada</option>
                        <option value="cancelada">Cancelada</option>
                        <option value="rejeitada">Rejeitada</option>
                    </select>
                </div>

                <div class="form-group">
                    <label for="value-range">Faixa de Valor</label>
                    <div class="value-range">
                        <input type="number" id="value-min" placeholder="Mín" step="0.01">
                        <input type="number" id="value-max" placeholder="Máx" step="0.01">
                    </div>
                </div>
            </div>

            <div class="search-actions">
                <button type="submit" class="btn btn-primary">🔍 Buscar</button>
                <button type="button" class="btn btn-secondary" onclick="clearFilters()">🗑️ Limpar</button>
            </div>
        </form>
    </div>

    <!-- Resultados -->
    <div class="results-panel">
        <div class="results-header">
            <div class="results-stats">
                <span id="results-count">1 nota fiscal encontrada</span>
                <span class="results-total">Total: <strong id="results-total-value">R$ 4.232,00</strong></span>
            </div>
            <div class="results-controls">
                <select id="page-size">
                    <option value="25" selected>25 por página</option>
                    <option value="50">50 por página</option>
                    <option value="100">100 por página</option>
                </select>
            </div>
        </div>

        <!-- Tabela de Resultados -->
        <div class="table-responsive">
            <table class="invoices-table">
                <thead>
                    <tr>
                        <th class="sortable" data-field="numero">NFe</th>
                        <th class="sortable" data-field="data_emissao">Data</th>
                        <th class="sortable" data-field="client_razao_social">Cliente</th>
                        <th class="sortable" data-field="valor_total">Valor</th>
                        <th>Status</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody id="invoices-table-body">
                    <!-- Linha da NFe 4001 existente -->
                    <tr data-invoice-id="existing-4001">
                        <td><strong>4001</strong></td>
                        <td>24/09/2025</td>
                        <td>
                            <strong>DMB Construções Ltda EPP</strong>
                            <br><small>47.152.982/0001-09</small>
                        </td>
                        <td class="text-right">
                            <strong>R$ 4.232,00</strong>
                        </td>
                        <td>
                            <span class="status-badge status-autorizada">✅ Autorizada</span>
                            <br><small>Protocolo: 135252818109157</small>
                        </td>
                        <td>
                            <div class="btn-group">
                                <button class="btn btn-sm btn-primary" onclick="viewInvoice('4001')">👁️</button>
                                <button class="btn btn-sm btn-success" onclick="downloadPDF('4001')">📄</button>
                                <button class="btn btn-sm btn-info" onclick="downloadXML('4001')">📋</button>
                                <button class="btn btn-sm btn-warning" onclick="resendEmail('4001')">📧</button>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</div>
```

### FASE 3: FUNCIONALIDADES DE CONSULTA

**3.1 JavaScript de Controle**
```javascript
// js/invoices/history.js
class InvoiceHistoryManager {
    constructor() {
        this.currentFilters = {};
        this.currentSort = { field: 'data_emissao', direction: 'desc' };

        this.initializeData();
        this.setupEventListeners();
    }

    initializeData() {
        // Carregar dados iniciais (incluindo NFe 4001)
        this.loadInvoices();
    }

    async loadInvoices() {
        try {
            const response = await fetch('/api/invoices/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    filters: this.currentFilters,
                    sort: this.currentSort,
                    page: 1,
                    pageSize: 25
                })
            });

            const result = await response.json();

            if (result.success) {
                this.displayInvoices(result.data.invoices);
                this.updateStatistics(result.data.statistics);
            }

        } catch (error) {
            this.showError('Erro ao carregar notas fiscais: ' + error.message);
        }
    }

    displayInvoices(invoices) {
        const tbody = document.getElementById('invoices-table-body');

        tbody.innerHTML = invoices.map(invoice => `
            <tr data-invoice-id="${invoice.invoice_id}">
                <td>
                    <strong>${invoice.numero}</strong>
                    <br><small>Série ${invoice.serie}</small>
                </td>
                <td>
                    ${this.formatDate(invoice.data_emissao)}
                    <br><small>${this.formatTime(invoice.data_emissao)}</small>
                </td>
                <td>
                    <strong>${invoice.client_razao_social}</strong>
                    <br><small>${invoice.client_cnpj}</small>
                </td>
                <td class="text-right">
                    <strong>${this.formatCurrency(invoice.valor_total)}</strong>
                </td>
                <td>
                    <span class="status-badge status-${invoice.status}">
                        ${this.getStatusIcon(invoice.status)} ${this.getStatusLabel(invoice.status)}
                    </span>
                    ${invoice.protocolo ? `<br><small>Protocolo: ${invoice.protocolo}</small>` : ''}
                </td>
                <td>
                    <div class="btn-group">
                        <button class="btn btn-sm btn-primary" onclick="viewInvoiceDetails('${invoice.invoice_id}')" title="Ver detalhes">
                            👁️
                        </button>
                        <button class="btn btn-sm btn-success" onclick="downloadInvoicePDF('${invoice.invoice_id}')" title="Download PDF">
                            📄
                        </button>
                        <button class="btn btn-sm btn-info" onclick="downloadInvoiceXML('${invoice.invoice_id}')" title="Download XML">
                            📋
                        </button>
                        <button class="btn btn-sm btn-warning" onclick="resendInvoiceEmail('${invoice.invoice_id}')" title="Reenviar email">
                            📧
                        </button>
                        ${invoice.status === 'autorizada' ? `
                            <button class="btn btn-sm btn-danger" onclick="showCancelModal('${invoice.invoice_id}')" title="Cancelar NFe">
                                ❌
                            </button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `).join('');
    }
}
```

### FASE 4: VISUALIZAÇÃO DETALHADA

**4.1 Modal de Detalhes da NFe**
```html
<!-- Modal de visualização detalhada -->
<div id="invoice-details-modal" class="modal">
    <div class="modal-content modal-large">
        <div class="modal-header">
            <h3>NFe 4001 - Detalhes</h3>
            <button class="modal-close" onclick="closeInvoiceModal()">×</button>
        </div>
        <div class="modal-body">
            <div class="invoice-details-tabs">
                <ul class="nav-tabs">
                    <li><a href="#tab-general" class="active">Dados Gerais</a></li>
                    <li><a href="#tab-products">Produtos</a></li>
                    <li><a href="#tab-payment">Pagamento</a></li>
                    <li><a href="#tab-transport">Transporte</a></li>
                    <li><a href="#tab-history">Histórico</a></li>
                </ul>
            </div>

            <div class="tab-content">
                <div id="tab-general" class="tab-pane active">
                    <div class="details-grid">
                        <div class="detail-group">
                            <h4>NFe</h4>
                            <p><strong>Número:</strong> 4001</p>
                            <p><strong>Série:</strong> 1</p>
                            <p><strong>Chave:</strong> 35250914674829000184550010000040011198584543</p>
                            <p><strong>Protocolo:</strong> 135252818109157</p>
                        </div>

                        <div class="detail-group">
                            <h4>Cliente</h4>
                            <p><strong>Razão Social:</strong> DMB Construções Ltda EPP</p>
                            <p><strong>CNPJ:</strong> 47.152.982/0001-09</p>
                            <p><strong>IE:</strong> 206797914110</p>
                        </div>

                        <div class="detail-group">
                            <h4>Valores</h4>
                            <p><strong>Valor Total:</strong> R$ 4.232,00</p>
                            <p><strong>CFOP:</strong> 5405</p>
                            <p><strong>Natureza:</strong> Venda de mercadoria adquirida de terceiros</p>
                        </div>
                    </div>
                </div>

                <div id="tab-products" class="tab-pane">
                    <table class="table">
                        <thead>
                            <tr>
                                <th>Código</th>
                                <th>Descrição</th>
                                <th>Qtd</th>
                                <th>Vl. Unit.</th>
                                <th>Total</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>RAL6017-15L</td>
                                <td>TINTA EPOXI DUPLA FUNÇÃO 15L RAL 6017</td>
                                <td>2,0000</td>
                                <td>R$ 1.375,20</td>
                                <td>R$ 2.750,40</td>
                            </tr>
                            <tr>
                                <td>CAT-3L</td>
                                <td>CATALISADOR 3 LTS</td>
                                <td>2,0000</td>
                                <td>R$ 343,80</td>
                                <td>R$ 687,60</td>
                            </tr>
                            <!-- Outros produtos... -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
```

### FASE 5: RELATÓRIOS E EXPORTAÇÃO

**5.1 Sistema de Relatórios**
```php
// services/InvoiceReportService.php
class InvoiceReportService {
    public function generatePeriodReport(string $startDate, string $endDate): array {
        $invoices = $this->database->select(
            'SELECT * FROM invoices WHERE data_emissao BETWEEN ? AND ? ORDER BY data_emissao',
            [$startDate, $endDate]
        );

        return [
            'period' => ['start' => $startDate, 'end' => $endDate],
            'summary' => [
                'total_invoices' => count($invoices),
                'total_value' => array_sum(array_column($invoices, 'valor_total')),
                'by_status' => $this->groupByStatus($invoices),
                'by_client' => $this->groupByClient($invoices)
            ],
            'invoices' => $invoices
        ];
    }

    public function exportToCSV(array $filters = []): string {
        $invoices = $this->searchInvoices($filters);

        $csv = "Número NFe;Data;Cliente;CNPJ;Valor;Status;Protocolo\n";

        foreach ($invoices as $invoice) {
            $csv .= sprintf(
                "%d;%s;%s;%s;%s;%s;%s\n",
                $invoice['numero'],
                date('d/m/Y', strtotime($invoice['data_emissao'])),
                $this->escapeCsv($invoice['client_razao_social']),
                $invoice['client_cnpj'],
                number_format($invoice['valor_total'], 2, ',', '.'),
                $invoice['status'],
                $invoice['protocolo'] ?? ''
            );
        }

        return $csv;
    }
}
```

## INTEGRAÇÃO COM SISTEMA EXISTENTE

### Integração Automática na Emissão
```php
// Adicionar no emitir_nfe_PRODUCAO.php após autorização
if ($status == '100') {
    // Indexar NFe automaticamente
    $indexingService = new InvoiceIndexingService();
    $indexingService->indexNewInvoice($xmlAssinado, $response);

    // Enviar email se configurado
    if ($clientEmail = $this->getClientEmail($clientId)) {
        $emailService = new EmailService();
        $emailService->sendInvoiceEmail($clientId, $numeroNFe);
    }
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Dados reais já existem para indexação
**COMPLEXIDADE:** 🔶 **MÉDIA** - Sistema de consulta com filtros avançados
**BENEFÍCIOS PRINCIPAIS:**
- Histórico completo de todas as NFes emitidas
- Busca avançada por múltiplos critérios
- Visualização detalhada com todos os dados
- Relatórios gerenciais por período
- Exportação para análises externas
- Integração com ações (cancelar, reenviar email)

**DEPENDÊNCIAS CRÍTICAS:**
- Base de dados para consultas rápidas
- Indexação automática de novas NFes
- Sistema de arquivos organizados
- Interface responsiva para grandes volumes

**FUNCIONALIDADES IMPLEMENTADAS:**
1. **Consulta avançada** com filtros múltiplos
2. **Visualização detalhada** em modal
3. **Download direto** de XML e PDF
4. **Reenvio de emails** para clientes
5. **Relatórios gerenciais** por período
6. **Exportação** em CSV/Excel
7. **Cancelamento** de NFes autorizadas
8. **Histórico completo** de operações

**MARCO DE CONCLUSÃO:**
Sistema completo de consulta histórica implementado, permitindo gestão total do histórico fiscal com busca avançada, relatórios e todas as operações necessárias para um sistema comercial profissional.