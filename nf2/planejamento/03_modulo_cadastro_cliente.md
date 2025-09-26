# PLANEJAMENTO - TÓPICO 3: MÓDULO DE CADASTRO DO CLIENTE

## ANÁLISE DO ESTADO ATUAL

### DADOS EXISTENTES NO SISTEMA
- ✅ **Cliente real cadastrado:** DMB Construções Ltda EPP
- ✅ **Dados estruturados:** CNPJ, IE, endereço completo, telefone, email
- ✅ **Classe DadosNFe:** getDestinatario() retorna dados formatados
- ✅ **Validação fiscal:** CFOP 5405 para operação intraestadual (SP→SP)

### GAPS IDENTIFICADOS
- ❌ **Interface de cadastro:** Não existe formulário web
- ❌ **Base de clientes:** Dados hardcoded, não há sistema de múltiplos clientes
- ❌ **Automação CNPJ:** Não há integração com APIs públicas
- ❌ **Validação automática:** CFOP e outros campos calculados manualmente

## VIABILIDADE TÉCNICA

### AVALIAÇÃO DE INTEGRAÇÕES EXTERNAS

**APIs de CNPJ Disponíveis:**
- ✅ **ReceitaWS:** Free, 3 requests/min, dados básicos
- ✅ **BrasilAPI:** Free, sem rate limit, dados completos
- ✅ **CNPJ.ws:** Free tier + pago, dados detalhados
- ⚠️ **API Receita Federal:** Oficial mas instável

**APIs de CEP Disponíveis:**
- ✅ **ViaCEP:** Free, estável, dados completos
- ✅ **Correios:** Oficial, gratuito
- ✅ **BrasilAPI:** Free, múltiplas fontes

### ESTRUTURA DE DADOS PROPOSTA

```json
{
  "client_id": "uuid",
  "cnpj": "47152982000109",
  "cnpj_formatted": "47.152.982/0001-09",
  "razao_social": "DMB Construções Ltda EPP",
  "nome_fantasia": "DMB Construtora",
  "apelido": "DMB", // Campo customizável pelo usuário
  "inscricao_estadual": "206797914110",
  "endereco": {
    "logradouro": "Al Venezuela",
    "numero": "458",
    "complemento": "",
    "bairro": "Alphaville",
    "cidade": "Barueri",
    "uf": "SP",
    "cep": "06470280",
    "codigo_municipio": "3505708"
  },
  "contatos": {
    "telefone": "1197383680",
    "email": "comercial@dmbconstrutora.com.br"
  },
  "fiscal": {
    "regime_tributario": "lucro_presumido",
    "cfop_padrao": 5405, // Calculado automaticamente
    "operacao_tipo": "intraestadual" // SP para SP
  },
  "metadata": {
    "data_cadastro": "2025-09-24T17:30:00Z",
    "ultima_atualizacao": "2025-09-24T17:30:00Z",
    "fonte_dados": "api_brasil_api", // ou "manual" ou "ai_extraction"
    "validado": true
  }
}
```

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: FORMULÁRIO BASE E VALIDAÇÕES

**1.1 Interface HTML/CSS**
```html
<!-- Formulário responsivo com validação em tempo real -->
<form id="client-registration-form" class="client-form">
  <div class="form-section">
    <h3>Dados Fiscais</h3>

    <div class="form-group">
      <label for="cnpj">CNPJ *</label>
      <input
        type="text"
        id="cnpj"
        name="cnpj"
        placeholder="00.000.000/0000-00"
        pattern="\d{2}\.\d{3}\.\d{3}\/\d{4}\-\d{2}"
        data-auto-fetch="true"
        required
      >
      <div class="field-actions">
        <button type="button" class="btn-api-search" data-target="cnpj">
          🔍 Buscar automaticamente
        </button>
        <button type="button" class="btn-upload-docs">
          📄 Carregar documentos
        </button>
      </div>
    </div>

    <div class="form-group">
      <label for="inscricao_estadual">Inscrição Estadual *</label>
      <input type="text" id="inscricao_estadual" name="inscricao_estadual" required>
    </div>
  </div>

  <div class="form-section">
    <h3>Identificação</h3>
    <!-- Campos de razão social, nome fantasia, apelido -->
  </div>

  <div class="form-section">
    <h3>Endereço</h3>
    <!-- Campos de endereço com automação por CEP -->
  </div>

  <div class="form-section">
    <h3>Contatos</h3>
    <!-- Telefone e email opcionais -->
  </div>
</form>
```

**1.2 Validação JavaScript em Tempo Real**
```javascript
class ClientFormValidator {
    constructor(formId) {
        this.form = document.getElementById(formId);
        this.setupValidation();
        this.setupAutomation();
    }

    setupValidation() {
        // CNPJ validation
        const cnpjField = this.form.querySelector('#cnpj');
        cnpjField.addEventListener('input', (e) => {
            this.formatCNPJ(e.target);
            this.validateCNPJ(e.target);
        });

        cnpjField.addEventListener('blur', (e) => {
            if (this.isValidCNPJ(e.target.value)) {
                this.triggerCNPJSearch(e.target.value);
            }
        });

        // CEP validation
        const cepField = this.form.querySelector('#cep');
        cepField.addEventListener('blur', (e) => {
            if (this.isValidCEP(e.target.value)) {
                this.triggerCEPSearch(e.target.value);
            }
        });
    }

    validateCNPJ(field) {
        const cnpj = field.value.replace(/\D/g, '');

        if (cnpj.length === 14) {
            if (this.isCNPJValid(cnpj)) {
                this.setFieldState(field, 'valid');
                this.checkExistingClient(cnpj);
            } else {
                this.setFieldState(field, 'invalid', 'CNPJ inválido');
            }
        } else if (cnpj.length > 0) {
            this.setFieldState(field, 'incomplete');
        }
    }

    async checkExistingClient(cnpj) {
        try {
            const response = await fetch(`/api/clients/check/${cnpj}`);
            const data = await response.json();

            if (data.exists) {
                this.showExistingClientDialog(data.client);
            }
        } catch (error) {
            console.error('Error checking existing client:', error);
        }
    }

    showExistingClientDialog(clientData) {
        const dialog = `
            <div class="modal" id="existing-client-modal">
                <div class="modal-content">
                    <h3>Cliente já cadastrado</h3>
                    <p>Este CNPJ já está cadastrado:</p>
                    <p><strong>${clientData.razao_social}</strong></p>
                    <div class="modal-actions">
                        <button onclick="this.loadExistingClient()">Carregar dados</button>
                        <button onclick="this.continueNewRegistration()">Cadastrar mesmo assim</button>
                        <button onclick="this.closeModal()">Cancelar</button>
                    </div>
                </div>
            </div>
        `;
        document.body.insertAdjacentHTML('beforeend', dialog);
    }
}
```

### FASE 2: AUTOMAÇÃO POR CNPJ

**2.1 Integração com APIs Públicas**
```php
// api/external/cnpj-lookup.php
class CNPJLookupService {
    private $providers = [];

    public function __construct() {
        $this->providers = [
            new BrasilAPIProvider(),
            new ReceitaWSProvider(),
            new CNPJWSProvider()
        ];
    }

    public function lookupCNPJ(string $cnpj): array {
        $cnpj = preg_replace('/\D/', '', $cnpj);

        if (!$this->isValidCNPJ($cnpj)) {
            throw new InvalidCNPJException();
        }

        foreach ($this->providers as $provider) {
            try {
                $data = $provider->fetch($cnpj);

                if ($this->isDataValid($data)) {
                    return $this->normalizeData($data, $provider->getName());
                }

            } catch (Exception $e) {
                $this->logProviderError($provider->getName(), $e);
                continue;
            }
        }

        throw new CNPJNotFoundExceptionz();
    }

    private function normalizeData(array $rawData, string $provider): array {
        return [
            'cnpj' => $this->formatCNPJ($rawData['cnpj']),
            'razao_social' => $rawData['nome'] ?? $rawData['razao_social'],
            'nome_fantasia' => $rawData['fantasia'] ?? $rawData['nome_fantasia'] ?? '',
            'endereco' => [
                'logradouro' => $rawData['logradouro'],
                'numero' => $rawData['numero'] ?? '',
                'complemento' => $rawData['complemento'] ?? '',
                'bairro' => $rawData['bairro'],
                'cidade' => $rawData['municipio'],
                'uf' => $rawData['uf'],
                'cep' => $this->formatCEP($rawData['cep'])
            ],
            'contatos' => [
                'telefone' => $rawData['telefone'] ?? '',
                'email' => $rawData['email'] ?? ''
            ],
            'situacao' => $rawData['situacao'] ?? 'ATIVA',
            'data_abertura' => $rawData['abertura'] ?? null,
            'provider' => $provider
        ];
    }
}

class BrasilAPIProvider implements CNPJProviderInterface {
    private $baseUrl = 'https://brasilapi.com.br/api/cnpj/v1/';

    public function fetch(string $cnpj): array {
        $url = $this->baseUrl . $cnpj;

        $response = $this->httpClient->get($url, [
            'timeout' => 10,
            'headers' => [
                'User-Agent' => 'MP-Tintas-NFe-System/1.0'
            ]
        ]);

        if ($response->getStatusCode() !== 200) {
            throw new ProviderException('BrasilAPI returned error: ' . $response->getStatusCode());
        }

        return json_decode($response->getBody(), true);
    }

    public function getName(): string {
        return 'brasil_api';
    }
}
```

**2.2 Endpoint API para Frontend**
```php
// api/clients/cnpj-search.php
class CNPJSearchController {
    private $cnpjService;
    private $clientRepository;

    public function search() {
        $cnpj = $this->getParameter('cnpj');

        try {
            // Primeiro verifica se já existe na base local
            $existingClient = $this->clientRepository->findByCNPJ($cnpj);
            if ($existingClient) {
                return $this->jsonResponse([
                    'success' => true,
                    'source' => 'local_database',
                    'data' => $existingClient,
                    'message' => 'Cliente encontrado na base local'
                ]);
            }

            // Se não existe, busca em APIs externas
            $externalData = $this->cnpjService->lookupCNPJ($cnpj);

            // Calcula CFOP baseado na UF
            $cfop = $this->calculateCFOP($externalData['endereco']['uf']);
            $externalData['fiscal'] = ['cfop_padrao' => $cfop];

            return $this->jsonResponse([
                'success' => true,
                'source' => 'external_api',
                'data' => $externalData,
                'message' => 'Dados obtidos via API externa'
            ]);

        } catch (Exception $e) {
            return $this->jsonError($e->getMessage(), 404);
        }
    }

    private function calculateCFOP(string $clientUF): int {
        $companyUF = 'SP'; // UF da MP Tintas

        return ($clientUF === $companyUF) ? 5405 : 6404; // Intra vs Inter-estadual
    }
}
```

### FASE 3: SISTEMA DE UPLOAD E PROCESSAMENTO IA

**2.3 Interface de Upload**
```javascript
class DocumentUploadHandler {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.setupDropZone();
    }

    setupDropZone() {
        this.container.innerHTML = `
            <div class="upload-zone" id="upload-zone">
                <div class="upload-icon">📄</div>
                <p>Arraste documentos aqui ou clique para selecionar</p>
                <p class="upload-formats">Formatos: PDF, JPG, PNG, DOC, DOCX</p>
                <input type="file" id="file-input" multiple
                       accept=".pdf,.jpg,.jpeg,.png,.doc,.docx,.txt">
            </div>
            <div class="upload-progress" id="upload-progress" style="display:none">
                <div class="progress-bar">
                    <div class="progress-fill"></div>
                </div>
                <p class="progress-text">Processando documentos com IA...</p>
            </div>
        `;

        this.bindEvents();
    }

    async handleFiles(files) {
        this.showProgressBar();

        try {
            const formData = new FormData();
            Array.from(files).forEach(file => {
                formData.append('documents[]', file);
            });

            const response = await fetch('/api/ai/extract-client-data', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                this.populateFormFields(result.data);
                this.showSuccessMessage(result.confidence);
            } else {
                this.showErrorMessage(result.error);
            }

        } catch (error) {
            this.showErrorMessage('Erro ao processar documentos: ' + error.message);
        } finally {
            this.hideProgressBar();
        }
    }

    populateFormFields(data) {
        // Popular campos do formulário com dados extraídos
        const fieldsMapping = {
            'cnpj': data.cnpj,
            'razao_social': data.razao_social,
            'nome_fantasia': data.nome_fantasia,
            'inscricao_estadual': data.ie,
            'logradouro': data.endereco?.logradouro,
            'numero': data.endereco?.numero,
            'bairro': data.endereco?.bairro,
            'cidade': data.endereco?.cidade,
            'uf': data.endereco?.uf,
            'cep': data.endereco?.cep,
            'telefone': data.contatos?.telefone,
            'email': data.contatos?.email
        };

        Object.entries(fieldsMapping).forEach(([fieldId, value]) => {
            if (value) {
                const field = document.getElementById(fieldId);
                if (field) {
                    field.value = value;
                    field.classList.add('ai-populated');
                }
            }
        });

        // Calcular CFOP automaticamente
        if (data.endereco?.uf) {
            this.calculateAndSetCFOP(data.endereco.uf);
        }
    }
}
```

### FASE 4: AUTOMAÇÃO DE ENDEREÇO POR CEP

**4.1 Integração ViaCEP**
```php
// api/external/cep-lookup.php
class CEPLookupService {
    private $providers = [
        'viacep' => 'https://viacep.com.br/ws/{cep}/json/',
        'brasilapi' => 'https://brasilapi.com.br/api/cep/v1/{cep}',
        'correios' => 'https://ws.correios.com.br/cep/{cep}/json'
    ];

    public function lookupCEP(string $cep): array {
        $cep = preg_replace('/\D/', '', $cep);

        if (strlen($cep) !== 8) {
            throw new InvalidCEPException();
        }

        foreach ($this->providers as $provider => $url) {
            try {
                $response = $this->makeRequest(str_replace('{cep}', $cep, $url));

                if ($this->isValidResponse($response, $provider)) {
                    return $this->normalizeResponse($response, $provider);
                }

            } catch (Exception $e) {
                continue;
            }
        }

        throw new CEPNotFoundException();
    }

    private function normalizeResponse(array $response, string $provider): array {
        $mapping = [
            'viacep' => [
                'logradouro' => $response['logradouro'],
                'bairro' => $response['bairro'],
                'cidade' => $response['localidade'],
                'uf' => $response['uf'],
                'codigo_municipio' => $response['ibge'] ?? null
            ],
            'brasilapi' => [
                'logradouro' => $response['street'],
                'bairro' => $response['neighborhood'],
                'cidade' => $response['city'],
                'uf' => $response['state'],
                'codigo_municipio' => $response['city_ibge'] ?? null
            ]
        ];

        return $mapping[$provider] ?? [];
    }
}
```

**4.2 Frontend CEP Automation**
```javascript
class CEPAutomation {
    constructor() {
        this.cepField = document.getElementById('cep');
        this.setupCEPValidation();
    }

    setupCEPValidation() {
        this.cepField.addEventListener('input', (e) => {
            this.formatCEP(e.target);
        });

        this.cepField.addEventListener('blur', async (e) => {
            const cep = e.target.value.replace(/\D/g, '');

            if (cep.length === 8) {
                await this.lookupCEP(cep);
            }
        });
    }

    async lookupCEP(cep) {
        try {
            this.showCEPLoading(true);

            const response = await fetch(`/api/external/cep/${cep}`);
            const data = await response.json();

            if (data.success) {
                this.populateAddressFields(data.address);
                this.calculateCFOP(data.address.uf);
            } else {
                this.showCEPError('CEP não encontrado');
            }

        } catch (error) {
            this.showCEPError('Erro ao buscar CEP');
        } finally {
            this.showCEPLoading(false);
        }
    }

    populateAddressFields(address) {
        const fields = [
            'logradouro', 'bairro', 'cidade', 'uf'
        ];

        fields.forEach(field => {
            const element = document.getElementById(field);
            if (element && address[field]) {
                element.value = address[field];
                element.classList.add('auto-populated');
            }
        });

        // Focar no campo número
        document.getElementById('numero').focus();
    }

    calculateCFOP(clientUF) {
        const companyUF = 'SP';
        const cfop = (clientUF === companyUF) ? 5405 : 6404;

        document.getElementById('cfop_display').textContent = cfop;
        document.getElementById('cfop_hidden').value = cfop;
    }
}
```

### FASE 5: PERSISTÊNCIA E VALIDAÇÃO

**5.1 Sistema de Persistência**
```php
// models/Client.php
class Client {
    private $database;

    public function create(array $clientData): string {
        $clientId = $this->generateUUID();
        $cnpjNumbers = preg_replace('/\D/', '', $clientData['cnpj']);

        // Criar estrutura de diretório
        $clientDir = "/storage/clients/{$cnpjNumbers}";
        if (!is_dir($clientDir)) {
            mkdir($clientDir, 0755, true);
            mkdir("{$clientDir}/cadastral_docs", 0755);
            mkdir("{$clientDir}/fiscal_documents", 0755);
            mkdir("{$clientDir}/communications", 0755);
        }

        // Salvar dados estruturados
        $clientFile = "{$clientDir}/client_data.json";
        $dataToSave = array_merge($clientData, [
            'client_id' => $clientId,
            'cnpj_numbers' => $cnpjNumbers,
            'created_at' => date('c'),
            'updated_at' => date('c')
        ]);

        file_put_contents($clientFile, json_encode($dataToSave, JSON_PRETTY_PRINT));

        // Salvar no database para consultas rápidas
        $this->database->insert('clients', [
            'client_id' => $clientId,
            'cnpj' => $clientData['cnpj'],
            'cnpj_numbers' => $cnpjNumbers,
            'razao_social' => $clientData['razao_social'],
            'nome_fantasia' => $clientData['nome_fantasia'] ?? '',
            'apelido' => $clientData['apelido'] ?? '',
            'uf' => $clientData['endereco']['uf'],
            'cidade' => $clientData['endereco']['cidade'],
            'created_at' => date('c')
        ]);

        return $clientId;
    }

    public function findByCNPJ(string $cnpj): ?array {
        $cnpjNumbers = preg_replace('/\D/', '', $cnpj);
        $clientDir = "/storage/clients/{$cnpjNumbers}";
        $clientFile = "{$clientDir}/client_data.json";

        if (file_exists($clientFile)) {
            return json_decode(file_get_contents($clientFile), true);
        }

        return null;
    }

    public function update(string $clientId, array $data): bool {
        $client = $this->findById($clientId);
        if (!$client) return false;

        $client = array_merge($client, $data, [
            'updated_at' => date('c')
        ]);

        $cnpjNumbers = $client['cnpj_numbers'];
        $clientFile = "/storage/clients/{$cnpjNumbers}/client_data.json";

        return file_put_contents($clientFile, json_encode($client, JSON_PRETTY_PRINT)) !== false;
    }
}
```

**5.2 Validações Completas**
```php
// validation/ClientValidator.php
class ClientValidator {
    public function validate(array $data): ValidationResult {
        $errors = [];
        $warnings = [];

        // CNPJ obrigatório e válido
        if (empty($data['cnpj'])) {
            $errors['cnpj'] = 'CNPJ é obrigatório';
        } elseif (!$this->isValidCNPJ($data['cnpj'])) {
            $errors['cnpj'] = 'CNPJ inválido';
        }

        // Razão Social obrigatória
        if (empty($data['razao_social'])) {
            $errors['razao_social'] = 'Razão Social é obrigatória';
        }

        // Endereço obrigatório
        $requiredAddressFields = ['logradouro', 'cidade', 'uf', 'cep'];
        foreach ($requiredAddressFields as $field) {
            if (empty($data['endereco'][$field])) {
                $errors["endereco.{$field}"] = "{$field} é obrigatório";
            }
        }

        // CEP válido
        if (!empty($data['endereco']['cep']) && !$this->isValidCEP($data['endereco']['cep'])) {
            $errors['endereco.cep'] = 'CEP inválido';
        }

        // Email válido (se preenchido)
        if (!empty($data['contatos']['email']) && !filter_var($data['contatos']['email'], FILTER_VALIDATE_EMAIL)) {
            $warnings['contatos.email'] = 'Email com formato inválido';
        }

        // Verificar se CNPJ já existe
        if (!empty($data['cnpj'])) {
            $existing = $this->clientRepository->findByCNPJ($data['cnpj']);
            if ($existing && $existing['client_id'] !== ($data['client_id'] ?? null)) {
                $errors['cnpj'] = 'CNPJ já cadastrado no sistema';
            }
        }

        return new ValidationResult($errors, $warnings);
    }

    private function isValidCNPJ(string $cnpj): bool {
        $cnpj = preg_replace('/\D/', '', $cnpj);

        if (strlen($cnpj) !== 14) return false;
        if (preg_match('/^(\d)\1*$/', $cnpj)) return false; // Todos dígitos iguais

        // Validação dos dígitos verificadores
        $weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
        $weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];

        $sum1 = 0;
        for ($i = 0; $i < 12; $i++) {
            $sum1 += $cnpj[$i] * $weights1[$i];
        }
        $digit1 = (11 - ($sum1 % 11)) % 10;

        $sum2 = 0;
        for ($i = 0; $i < 13; $i++) {
            $sum2 += $cnpj[$i] * $weights2[$i];
        }
        $digit2 = (11 - ($sum2 % 11)) % 10;

        return $cnpj[12] == $digit1 && $cnpj[13] == $digit2;
    }
}
```

## INTERFACE DE USUÁRIO COMPLETA

### FLUXOS DE INTERAÇÃO

**Fluxo 1: CNPJ + Auto-busca**
1. Usuário digita CNPJ
2. Sistema formata automaticamente
3. Ao sair do campo: busca automática
4. Popula todos os campos encontrados
5. Usuário confirma/ajusta dados
6. Salva cliente

**Fluxo 2: Upload de Documentos**
1. Usuário arrasta documentos
2. Sistema processa com IA
3. Extrai e popula campos
4. Mostra confiança da extração
5. Usuário valida dados
6. Salva cliente

**Fluxo 3: Entrada Manual**
1. Usuário preenche manualmente
2. CEP auto-popula endereço
3. CFOP calculado automaticamente
4. Validações em tempo real
5. Salva cliente

### COMPONENTES VISUAIS

```css
/* Estilos para feedback de automação */
.field-automated {
    border-left: 4px solid #28a745;
    background-color: #f8fff9;
}

.field-ai-populated {
    border-left: 4px solid #007bff;
    background-color: #f8f9ff;
}

.field-manual {
    border-left: 4px solid #6c757d;
}

.confidence-indicator {
    display: inline-flex;
    align-items: center;
    margin-left: 8px;
    font-size: 0.8em;
}

.confidence-high { color: #28a745; }
.confidence-medium { color: #ffc107; }
.confidence-low { color: #dc3545; }

/* Loading states */
.field-loading {
    position: relative;
    opacity: 0.6;
}

.field-loading::after {
    content: "";
    position: absolute;
    right: 10px;
    top: 50%;
    width: 16px;
    height: 16px;
    border: 2px solid #007bff;
    border-radius: 50%;
    border-top-color: transparent;
    animation: spin 1s linear infinite;
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Integrações disponíveis e sistema base funcional
**COMPLEXIDADE:** 🔶 **MÉDIA** - Múltiplas integrações requerem sistema de fallback robusto
**DEPENDÊNCIAS CRÍTICAS:**
- APIs públicas (CNPJ/CEP) com fallback
- Sistema de IA para processamento de documentos
- Validações fiscais automáticas
- Interface responsiva com feedback em tempo real

**BENEFÍCIOS IDENTIFICADOS:**
- Redução drástica de digitação manual
- Eliminação de erros de CNPJ/endereço
- Cálculo automático de CFOP
- Base de clientes estruturada e pesquisável
- Rastreabilidade da origem dos dados

**RISCOS MITIGADOS:**
- APIs indisponíveis → sistema de fallback para entrada manual
- Dados incorretos → validação e confirmação do usuário obrigatórias
- Performance → cache de consultas e consultas assíncronas
- Segurança → sanitização de dados e logs de auditoria