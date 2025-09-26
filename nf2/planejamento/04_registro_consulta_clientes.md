# PLANEJAMENTO - TÓPICO 4: SISTEMA DE REGISTRO E CONSULTA DE CLIENTES

## ANÁLISE DO ESTADO ATUAL

### ESTRUTURA EXISTENTE
- ✅ **Cliente validado:** DMB Construções com dados completos
- ✅ **Classe estruturada:** DadosNFe::getDestinatario()
- ✅ **Diretório funcional:** Sistema de pastas /clients/ não implementado ainda
- ❌ **Sistema de consulta:** Não existe interface de busca/listagem
- ❌ **Persistência múltipla:** Dados hardcoded, não há base de clientes

### ANÁLISE DE NECESSIDADES
Baseado no sistema funcional, identificamos que:
1. **Armazenamento híbrido** é necessário (filesystem + database)
2. **Consultas rápidas** requerem indexação adequada
3. **Integridade referencial** com NFes emitidas é crítica
4. **Backup e versionamento** são obrigatórios para dados fiscais

## VIABILIDADE TÉCNICA

### ARQUITETURA DE ARMAZENAMENTO PROPOSTA

**Filesystem Hierárquico:**
```
/storage/clients/
├── 14674829000184/                    # CNPJ MP Tintas (emitente)
├── 47152982000109/                    # CNPJ DMB (destinatário existente)
│   ├── client_data.json              # Dados estruturados
│   ├── cadastral_docs/               # Documentos originais
│   │   ├── contrato_social.pdf
│   │   ├── comprovante_endereco.pdf
│   │   └── inscricao_estadual.pdf
│   ├── fiscal_documents/             # XMLs e PDFs das NFes
│   │   ├── 4001/
│   │   │   ├── nfe.xml
│   │   │   ├── danfe.pdf
│   │   │   └── sefaz_response.xml
│   │   └── 4002/
│   └── communications/               # Logs de emails
│       ├── 2025-09-24_nfe4001_sent.log
│       └── email_templates/
└── backup/
    └── daily/
        └── 2025-09-24/
```

**Database para Consultas Rápidas (SQLite):**
```sql
CREATE TABLE clients (
    client_id TEXT PRIMARY KEY,
    cnpj TEXT UNIQUE NOT NULL,
    cnpj_numbers TEXT NOT NULL, -- Apenas números para indexação
    razao_social TEXT NOT NULL,
    nome_fantasia TEXT,
    apelido TEXT,
    uf TEXT NOT NULL,
    cidade TEXT NOT NULL,
    email TEXT,
    telefone TEXT,
    status TEXT DEFAULT 'ativo', -- ativo, inativo, bloqueado
    total_nfes INTEGER DEFAULT 0,
    valor_total_compras DECIMAL(15,2) DEFAULT 0.00,
    ultima_compra DATE,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

CREATE INDEX idx_clients_cnpj ON clients(cnpj_numbers);
CREATE INDEX idx_clients_razao_social ON clients(razao_social);
CREATE INDEX idx_clients_nome_fantasia ON clients(nome_fantasia);
CREATE INDEX idx_clients_apelido ON clients(apelido);
CREATE INDEX idx_clients_uf ON clients(uf);
CREATE INDEX idx_clients_status ON clients(status);
CREATE INDEX idx_clients_search ON clients(razao_social, nome_fantasia, apelido);

-- Tabela para histórico de alterações
CREATE TABLE client_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT NOT NULL,
    field_changed TEXT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    changed_by TEXT,
    changed_at DATETIME NOT NULL,
    FOREIGN KEY (client_id) REFERENCES clients(client_id)
);
```

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: SISTEMA DE ARMAZENAMENTO

**1.1 Classe de Repositório Híbrido**
```php
// repositories/ClientRepository.php
class ClientRepository {
    private $database;
    private $storageBasePath;

    public function __construct(Database $db) {
        $this->database = $db;
        $this->storageBasePath = '/storage/clients';
    }

    public function create(array $clientData): string {
        $clientId = $this->generateUUID();
        $cnpjNumbers = preg_replace('/\D/', '', $clientData['cnpj']);

        // Criar estrutura de diretórios
        $this->createClientDirectoryStructure($cnpjNumbers);

        // Salvar arquivo JSON completo
        $this->saveClientDataFile($cnpjNumbers, array_merge($clientData, [
            'client_id' => $clientId,
            'cnpj_numbers' => $cnpjNumbers,
            'created_at' => date('c'),
            'updated_at' => date('c')
        ]));

        // Salvar dados de consulta no database
        $this->database->insert('clients', $this->extractSearchableData($clientData, $clientId));

        $this->logAction('create', $clientId, 'Cliente criado');

        return $clientId;
    }

    public function findById(string $clientId): ?array {
        // Primeiro busca no database para obter CNPJ
        $clientRecord = $this->database->selectOne(
            'SELECT cnpj_numbers FROM clients WHERE client_id = ?',
            [$clientId]
        );

        if (!$clientRecord) return null;

        // Carrega dados completos do arquivo JSON
        return $this->loadClientDataFile($clientRecord['cnpj_numbers']);
    }

    public function findByCNPJ(string $cnpj): ?array {
        $cnpjNumbers = preg_replace('/\D/', '', $cnpj);
        return $this->loadClientDataFile($cnpjNumbers);
    }

    public function search(ClientSearchCriteria $criteria): ClientSearchResult {
        $query = $this->buildSearchQuery($criteria);
        $totalCount = $this->getTotalCount($criteria);

        $clients = $this->database->select($query, $criteria->getParameters());

        return new ClientSearchResult(
            $clients,
            $totalCount,
            $criteria->getPage(),
            $criteria->getPageSize()
        );
    }

    private function createClientDirectoryStructure(string $cnpjNumbers): void {
        $basePath = "{$this->storageBasePath}/{$cnpjNumbers}";
        $directories = [
            $basePath,
            "{$basePath}/cadastral_docs",
            "{$basePath}/fiscal_documents",
            "{$basePath}/communications"
        ];

        foreach ($directories as $dir) {
            if (!is_dir($dir)) {
                mkdir($dir, 0755, true);
            }
        }
    }

    private function saveClientDataFile(string $cnpjNumbers, array $data): void {
        $filePath = "{$this->storageBasePath}/{$cnpjNumbers}/client_data.json";
        file_put_contents($filePath, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));

        // Backup da versão anterior
        $this->createBackup($cnpjNumbers, $data);
    }

    private function buildSearchQuery(ClientSearchCriteria $criteria): string {
        $query = "SELECT * FROM clients WHERE 1=1";
        $conditions = [];

        if ($criteria->getCnpj()) {
            $conditions[] = "cnpj_numbers LIKE ?";
        }

        if ($criteria->getRazaoSocial()) {
            $conditions[] = "(razao_social LIKE ? OR nome_fantasia LIKE ? OR apelido LIKE ?)";
        }

        if ($criteria->getUf()) {
            $conditions[] = "uf = ?";
        }

        if ($criteria->getStatus()) {
            $conditions[] = "status = ?";
        }

        if (!empty($conditions)) {
            $query .= " AND " . implode(" AND ", $conditions);
        }

        // Ordenação
        $orderBy = match($criteria->getSortField()) {
            'razao_social' => 'razao_social',
            'ultima_compra' => 'ultima_compra DESC',
            'valor_total' => 'valor_total_compras DESC',
            default => 'created_at DESC'
        };

        $query .= " ORDER BY {$orderBy}";

        // Paginação
        $query .= " LIMIT {$criteria->getPageSize()} OFFSET " .
                  ($criteria->getPage() - 1) * $criteria->getPageSize();

        return $query;
    }
}
```

**1.2 Critérios de Busca**
```php
// dto/ClientSearchCriteria.php
class ClientSearchCriteria {
    private ?string $cnpj = null;
    private ?string $razaoSocial = null;
    private ?string $uf = null;
    private ?string $status = null;
    private string $sortField = 'created_at';
    private string $sortDirection = 'desc';
    private int $page = 1;
    private int $pageSize = 25;

    public function setCnpj(string $cnpj): self {
        $this->cnpj = preg_replace('/\D/', '', $cnpj);
        return $this;
    }

    public function setGlobalSearch(string $search): self {
        // Busca global em razão social, nome fantasia e apelido
        $this->razaoSocial = $search;
        return $this;
    }

    public function getParameters(): array {
        $params = [];

        if ($this->cnpj) {
            $params[] = "%{$this->cnpj}%";
        }

        if ($this->razaoSocial) {
            // Para busca global, repetir o parâmetro 3 vezes
            $search = "%{$this->razaoSocial}%";
            $params[] = $search; // razao_social
            $params[] = $search; // nome_fantasia
            $params[] = $search; // apelido
        }

        if ($this->uf) {
            $params[] = $this->uf;
        }

        if ($this->status) {
            $params[] = $this->status;
        }

        return $params;
    }
}
```

### FASE 2: INTERFACE DE CONSULTA

**2.1 Página de Consulta HTML**
```html
<!-- pages/clients/index.html -->
<div class="client-search-page">
    <div class="page-header">
        <h1>Consulta de Clientes</h1>
        <div class="header-actions">
            <button class="btn btn-primary" onclick="openNewClientModal()">
                ➕ Novo Cliente
            </button>
            <button class="btn btn-secondary" onclick="exportClients()">
                📊 Exportar
            </button>
        </div>
    </div>

    <!-- Formulário de Busca -->
    <div class="search-panel">
        <form id="client-search-form" class="search-form">
            <div class="search-row">
                <div class="form-group">
                    <label for="search-global">Busca Geral</label>
                    <input type="text" id="search-global" name="global"
                           placeholder="Nome, Razão Social, Apelido ou CNPJ"
                           class="form-control">
                </div>

                <div class="form-group">
                    <label for="search-uf">UF</label>
                    <select id="search-uf" name="uf" class="form-control">
                        <option value="">Todas</option>
                        <option value="SP">São Paulo</option>
                        <option value="RJ">Rio de Janeiro</option>
                        <!-- Outros estados -->
                    </select>
                </div>

                <div class="form-group">
                    <label for="search-status">Status</label>
                    <select id="search-status" name="status" class="form-control">
                        <option value="">Todos</option>
                        <option value="ativo">Ativo</option>
                        <option value="inativo">Inativo</option>
                    </select>
                </div>

                <div class="form-group">
                    <button type="submit" class="btn btn-primary">🔍 Buscar</button>
                    <button type="button" class="btn btn-secondary" onclick="clearSearch()">
                        🗑️ Limpar
                    </button>
                </div>
            </div>
        </form>

        <!-- Filtros Salvos -->
        <div class="saved-filters">
            <span class="filter-label">Filtros Salvos:</span>
            <button class="btn btn-link" onclick="loadFilter('clientes_sp')">
                Clientes SP
            </button>
            <button class="btn btn-link" onclick="loadFilter('grandes_compradores')">
                Grandes Compradores
            </button>
            <button class="btn btn-link" onclick="saveCurrentFilter()">
                💾 Salvar Filtro Atual
            </button>
        </div>
    </div>

    <!-- Resultados -->
    <div class="results-panel">
        <div class="results-header">
            <div class="results-info">
                <span id="results-count">0 clientes encontrados</span>
            </div>
            <div class="results-controls">
                <label for="page-size">Itens por página:</label>
                <select id="page-size" onchange="changePageSize(this.value)">
                    <option value="10">10</option>
                    <option value="25" selected>25</option>
                    <option value="50">50</option>
                    <option value="100">100</option>
                </select>
            </div>
        </div>

        <!-- Tabela de Resultados -->
        <div class="table-container">
            <table class="clients-table" id="clients-table">
                <thead>
                    <tr>
                        <th class="sortable" data-field="cnpj">CNPJ</th>
                        <th class="sortable" data-field="razao_social">Razão Social</th>
                        <th class="sortable" data-field="nome_fantasia">Nome Fantasia</th>
                        <th>UF/Cidade</th>
                        <th class="sortable" data-field="total_nfes">NFes</th>
                        <th class="sortable" data-field="valor_total_compras">Total Compras</th>
                        <th class="sortable" data-field="ultima_compra">Última Compra</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody id="clients-table-body">
                    <!-- Resultados serão inseridos via JavaScript -->
                </tbody>
            </table>
        </div>

        <!-- Paginação -->
        <div class="pagination-container">
            <nav class="pagination" id="pagination-nav">
                <!-- Controles de paginação -->
            </nav>
        </div>
    </div>
</div>
```

**2.2 JavaScript de Controle**
```javascript
// js/clients/search.js
class ClientSearch {
    constructor() {
        this.currentPage = 1;
        this.pageSize = 25;
        this.currentSort = { field: 'created_at', direction: 'desc' };
        this.currentFilters = {};

        this.initializeEventListeners();
        this.loadClients();
    }

    initializeEventListeners() {
        // Formulário de busca
        document.getElementById('client-search-form')
            .addEventListener('submit', (e) => {
                e.preventDefault();
                this.performSearch();
            });

        // Busca em tempo real
        document.getElementById('search-global')
            .addEventListener('input', debounce(() => {
                this.performSearch();
            }, 500));

        // Ordenação por colunas
        document.querySelectorAll('.sortable').forEach(header => {
            header.addEventListener('click', () => {
                this.changeSorting(header.dataset.field);
            });
        });

        // Auto-save de filtros
        ['search-uf', 'search-status'].forEach(id => {
            document.getElementById(id).addEventListener('change', () => {
                this.performSearch();
            });
        });
    }

    async performSearch() {
        const formData = new FormData(document.getElementById('client-search-form'));

        const searchParams = {
            global: formData.get('global'),
            uf: formData.get('uf'),
            status: formData.get('status'),
            page: this.currentPage,
            pageSize: this.pageSize,
            sortField: this.currentSort.field,
            sortDirection: this.currentSort.direction
        };

        try {
            this.showLoading(true);

            const response = await fetch('/api/clients/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(searchParams)
            });

            const result = await response.json();

            if (result.success) {
                this.displayResults(result.data);
                this.updatePagination(result.pagination);
                this.updateResultsCount(result.total);
            } else {
                this.showError('Erro na busca: ' + result.error);
            }

        } catch (error) {
            this.showError('Erro de comunicação: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }

    displayResults(clients) {
        const tbody = document.getElementById('clients-table-body');

        if (clients.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="8" class="no-results">
                        Nenhum cliente encontrado
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = clients.map(client => `
            <tr data-client-id="${client.client_id}">
                <td>
                    <span class="cnpj">${this.formatCNPJ(client.cnpj)}</span>
                </td>
                <td>
                    <strong>${client.razao_social}</strong>
                    ${client.apelido ? `<br><small class="apelido">${client.apelido}</small>` : ''}
                </td>
                <td>${client.nome_fantasia || '-'}</td>
                <td>
                    <span class="uf-cidade">${client.uf}/${client.cidade}</span>
                </td>
                <td class="text-center">
                    <span class="badge ${client.total_nfes > 10 ? 'badge-success' : 'badge-secondary'}">
                        ${client.total_nfes}
                    </span>
                </td>
                <td class="text-right">
                    <span class="valor-total">
                        ${this.formatCurrency(client.valor_total_compras)}
                    </span>
                </td>
                <td>
                    ${client.ultima_compra ? this.formatDate(client.ultima_compra) : '-'}
                </td>
                <td class="actions">
                    <div class="btn-group">
                        <button class="btn btn-sm btn-primary"
                                onclick="viewClient('${client.client_id}')">
                            👁️ Ver
                        </button>
                        <button class="btn btn-sm btn-secondary"
                                onclick="editClient('${client.client_id}')">
                            ✏️ Editar
                        </button>
                        <button class="btn btn-sm btn-success"
                                onclick="newNFeForClient('${client.client_id}')">
                            📄 Nova NF
                        </button>
                    </div>
                </td>
            </tr>
        `).join('');

        // Adicionar eventos de clique nas linhas
        tbody.querySelectorAll('tr[data-client-id]').forEach(row => {
            row.addEventListener('dblclick', () => {
                viewClient(row.dataset.clientId);
            });
        });
    }

    changeSorting(field) {
        if (this.currentSort.field === field) {
            this.currentSort.direction = this.currentSort.direction === 'asc' ? 'desc' : 'asc';
        } else {
            this.currentSort.field = field;
            this.currentSort.direction = 'asc';
        }

        this.updateSortIndicators();
        this.performSearch();
    }

    updateSortIndicators() {
        // Limpar indicadores existentes
        document.querySelectorAll('.sortable').forEach(header => {
            header.classList.remove('sort-asc', 'sort-desc');
        });

        // Adicionar indicador atual
        const activeHeader = document.querySelector(`[data-field="${this.currentSort.field}"]`);
        if (activeHeader) {
            activeHeader.classList.add(`sort-${this.currentSort.direction}`);
        }
    }

    // Métodos de formatação
    formatCNPJ(cnpj) {
        return cnpj.replace(/^(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})$/, '$1.$2.$3/$4-$5');
    }

    formatCurrency(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    }

    formatDate(dateString) {
        return new Date(dateString).toLocaleDateString('pt-BR');
    }
}

// Funções globais para ações
function viewClient(clientId) {
    window.open(`/clients/view/${clientId}`, '_blank');
}

function editClient(clientId) {
    window.location.href = `/clients/edit/${clientId}`;
}

function newNFeForClient(clientId) {
    // Redirecionar para emissão com cliente pré-selecionado
    window.location.href = `/nfe/new?client_id=${clientId}`;
}

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Inicializar quando a página carregar
document.addEventListener('DOMContentLoaded', () => {
    new ClientSearch();
});
```

### FASE 3: OPERAÇÕES CRUD AVANÇADAS

**3.1 Visualização Detalhada**
```php
// controllers/ClientViewController.php
class ClientViewController {
    private $clientRepository;
    private $nfeRepository;

    public function view(string $clientId) {
        $client = $this->clientRepository->findById($clientId);

        if (!$client) {
            return $this->render404();
        }

        // Buscar histórico de NFes
        $nfes = $this->nfeRepository->findByClientId($clientId);

        // Calcular estatísticas
        $stats = $this->calculateClientStats($client, $nfes);

        return $this->render('clients/view', [
            'client' => $client,
            'nfes' => $nfes,
            'stats' => $stats,
            'breadcrumb' => $this->buildBreadcrumb($client)
        ]);
    }

    private function calculateClientStats(array $client, array $nfes): array {
        return [
            'total_nfes' => count($nfes),
            'total_value' => array_sum(array_column($nfes, 'valor_total')),
            'avg_value' => count($nfes) > 0 ? array_sum(array_column($nfes, 'valor_total')) / count($nfes) : 0,
            'first_purchase' => count($nfes) > 0 ? min(array_column($nfes, 'data_emissao')) : null,
            'last_purchase' => count($nfes) > 0 ? max(array_column($nfes, 'data_emissao')) : null,
            'months_active' => $this->calculateActiveMonths($nfes),
            'status_summary' => $this->groupNFesByStatus($nfes)
        ];
    }
}
```

**3.2 Sistema de Backup e Versionamento**
```php
// services/ClientBackupService.php
class ClientBackupService {
    private $backupBasePath;

    public function __construct() {
        $this->backupBasePath = '/storage/clients/backup';
    }

    public function createDailyBackup(): void {
        $date = date('Y-m-d');
        $backupDir = "{$this->backupBasePath}/daily/{$date}";

        if (!is_dir($backupDir)) {
            mkdir($backupDir, 0755, true);
        }

        // Copiar todos os client_data.json
        $clientsDir = '/storage/clients';
        $clientDirs = glob("{$clientsDir}/*/", GLOB_ONLYDIR);

        foreach ($clientDirs as $clientDir) {
            $cnpj = basename($clientDir);
            $sourceFile = "{$clientDir}/client_data.json";

            if (file_exists($sourceFile)) {
                $backupFile = "{$backupDir}/{$cnpj}_client_data.json";
                copy($sourceFile, $backupFile);
            }
        }

        // Comprimir backup após 7 dias
        $this->compressOldBackups();

        // Limpar backups muito antigos (manter 90 dias)
        $this->cleanupOldBackups();
    }

    public function createClientVersionBackup(string $cnpjNumbers, array $oldData): void {
        $versionDir = "/storage/clients/{$cnpjNumbers}/.versions";

        if (!is_dir($versionDir)) {
            mkdir($versionDir, 0755);
        }

        $timestamp = date('Y-m-d_H-i-s');
        $versionFile = "{$versionDir}/client_data_{$timestamp}.json";

        file_put_contents($versionFile, json_encode($oldData, JSON_PRETTY_PRINT));

        // Manter apenas últimas 30 versões
        $this->cleanupClientVersions($versionDir);
    }

    public function restoreClientVersion(string $cnpjNumbers, string $versionTimestamp): bool {
        $versionFile = "/storage/clients/{$cnpjNumbers}/.versions/client_data_{$versionTimestamp}.json";

        if (!file_exists($versionFile)) {
            return false;
        }

        $versionData = json_decode(file_get_contents($versionFile), true);
        $currentFile = "/storage/clients/{$cnpjNumbers}/client_data.json";

        // Fazer backup da versão atual antes de restaurar
        $this->createClientVersionBackup($cnpjNumbers,
            json_decode(file_get_contents($currentFile), true)
        );

        // Restaurar versão
        file_put_contents($currentFile, json_encode($versionData, JSON_PRETTY_PRINT));

        return true;
    }
}
```

### FASE 4: RELATÓRIOS E EXPORTAÇÃO

**4.1 Sistema de Exportação**
```php
// services/ClientExportService.php
class ClientExportService {
    public function exportToCSV(ClientSearchCriteria $criteria): string {
        $clients = $this->clientRepository->search($criteria);

        $csvContent = "CNPJ;Razão Social;Nome Fantasia;UF;Cidade;Email;Telefone;Total NFes;Valor Total;Última Compra\n";

        foreach ($clients->getClients() as $client) {
            $csvContent .= sprintf(
                "%s;%s;%s;%s;%s;%s;%s;%d;%s;%s\n",
                $client['cnpj'],
                $this->escapeCsv($client['razao_social']),
                $this->escapeCsv($client['nome_fantasia']),
                $client['uf'],
                $this->escapeCsv($client['cidade']),
                $client['email'],
                $client['telefone'],
                $client['total_nfes'],
                number_format($client['valor_total_compras'], 2, ',', '.'),
                $client['ultima_compra'] ? date('d/m/Y', strtotime($client['ultima_compra'])) : ''
            );
        }

        return $csvContent;
    }

    public function exportToExcel(ClientSearchCriteria $criteria): string {
        // Implementar usando PhpSpreadsheet ou similar
        // Retorna caminho do arquivo Excel gerado
    }

    public function generateReport(string $reportType, array $params = []): array {
        return match($reportType) {
            'top_clients' => $this->generateTopClientsReport($params),
            'geographic_distribution' => $this->generateGeographicReport($params),
            'activity_summary' => $this->generateActivityReport($params),
            default => throw new InvalidArgumentException('Tipo de relatório inválido')
        };
    }
}
```

## INTERFACE DE USUÁRIO COMPLETA

### DASHBOARD DE ESTATÍSTICAS

```html
<!-- Widgets de estatísticas na página de consulta -->
<div class="stats-dashboard">
    <div class="stat-card">
        <h3>Total Clientes</h3>
        <div class="stat-value" id="total-clients">0</div>
        <div class="stat-change">+5 este mês</div>
    </div>

    <div class="stat-card">
        <h3>Clientes Ativos</h3>
        <div class="stat-value" id="active-clients">0</div>
        <div class="stat-change">Últimos 30 dias</div>
    </div>

    <div class="stat-card">
        <h3>Estados</h3>
        <div class="stat-value" id="states-count">0</div>
        <div class="stat-breakdown" id="states-breakdown"></div>
    </div>

    <div class="stat-card">
        <h3>Volume Total</h3>
        <div class="stat-value" id="total-volume">R$ 0</div>
        <div class="stat-change">Vendas acumuladas</div>
    </div>
</div>
```

### FILTROS AVANÇADOS

```javascript
class AdvancedFilters {
    constructor() {
        this.savedFilters = this.loadSavedFilters();
        this.setupFilterUI();
    }

    setupFilterUI() {
        // Filtro por faixa de valores
        this.setupValueRangeFilter();

        // Filtro por período de última compra
        this.setupDateRangeFilter();

        // Filtro por quantidade de NFes
        this.setupNFeCountFilter();

        // Filtros salvos pelo usuário
        this.setupSavedFilters();
    }

    saveFilter(name, criteria) {
        this.savedFilters[name] = criteria;
        localStorage.setItem('client_saved_filters', JSON.stringify(this.savedFilters));
        this.updateSavedFiltersUI();
    }

    loadFilter(name) {
        if (this.savedFilters[name]) {
            this.applyCriteria(this.savedFilters[name]);
        }
    }
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Extensão natural do sistema de cadastro
**COMPLEXIDADE:** 🔶 **MÉDIA-BAIXA** - Operações CRUD padrão com busca otimizada
**BENEFÍCIOS PRINCIPAIS:**
- Base de clientes organizizada e consultável
- Histórico completo de relacionamento comercial
- Backup automático e versionamento
- Relatórios gerenciais integrados
- Interface intuitiva de busca multi-critério

**DEPENDÊNCIAS CRÍTICAS:**
- SQLite para consultas rápidas
- Sistema de filesystem para armazenamento completo
- Interface JavaScript responsiva
- Sistema de backup automatizado

**INTEGRAÇÕES NECESSÁRIAS:**
- Módulo de cadastro de clientes (dados de entrada)
- Sistema de emissão de NFe (histórico fiscal)
- Dashboard principal (estatísticas)
- Sistema de backup (integridade de dados)

**PERFORMANCE ESPERADA:**
- Consultas < 500ms para até 10.000 clientes
- Paginação eficiente com indexação adequada
- Backup diário automatizado
- Interface responsiva em qualquer dispositivo