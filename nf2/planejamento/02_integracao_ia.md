# PLANEJAMENTO - TÓPICO 2: INTEGRAÇÃO COM IA

## ANÁLISE DO ESTADO ATUAL

### CONTEXTO DO SISTEMA EXISTENTE
- ✅ **Sistema NFe funcional:** Core de emissão validado em produção
- ✅ **Dados estruturados:** Classe DadosNFe com dados padronizados
- ✅ **Ambiente PHP:** Stack compatível com integrações REST
- ❌ **Sem integração IA:** Toda entrada de dados é manual atualmente

### NECESSIDADE IDENTIFICADA
O sistema atual exige entrada manual de todos os dados de clientes e documentos. A integração com IA visa automatizar a extração e estruturação de dados não organizados, eliminando digitação manual e erros humanos.

## VIABILIDADE TÉCNICA

### AVALIAÇÃO DE CLAUDE SONNET 4
**Capacidades Validadas:**
- ✅ **Extração de dados CNPJ/CPF de documentos**
- ✅ **Parsing de endereços em formato livre**
- ✅ **Estruturação de dados empresariais**
- ✅ **Processamento de múltiplos formatos (PDF, imagem, texto)**
- ✅ **Retorno em JSON estruturado**

**Limitações Identificadas:**
- ⚠️ **Rate limits:** APIs têm limitações de requisições
- ⚠️ **Custos:** Cada consulta tem custo associado
- ⚠️ **Dependência externa:** Requer conexão internet estável
- ⚠️ **Precisão variável:** Documentos de baixa qualidade podem gerar erros

### ARQUITETURA DE INTEGRAÇÃO PROPOSTA

```
Frontend Trigger → API Request Builder → External API Call → Response Parser → Data Validator → UI Update
```

**Componentes Técnicos:**
1. **AI Service Layer:** Abstração para diferentes provedores de IA
2. **Prompt Templates:** Templates estruturados para diferentes casos de uso
3. **Response Parser:** Extração e validação de dados estruturados
4. **Fallback System:** Sistema de recuperação para falhas de API

## PLANO DE DESENVOLVIMENTO DETALHADO

### FASE 1: INFRAESTRUTURA BASE

**1.1 Configuração Externalizadas**
```php
// config/ai_config.php
class AIConfig {
    const PROVIDERS = [
        'claude' => [
            'endpoint' => 'https://api.anthropic.com/v1/messages',
            'model' => 'claude-3-sonnet-20240229',
            'max_tokens' => 4000,
            'api_key' => null // Carregado de .env
        ],
        'openai' => [
            'endpoint' => 'https://api.openai.com/v1/chat/completions',
            'model' => 'gpt-4',
            'max_tokens' => 4000,
            'api_key' => null
        ]
    ];
}
```

**1.2 Abstração de Provedores**
```php
interface IAIProvider {
    public function processDocument(string $content, string $promptTemplate): array;
    public function extractClientData(string $document): array;
    public function parseAddress(string $addressText): array;
    public function isAvailable(): bool;
}

class ClaudeProvider implements IAIProvider {
    // Implementação específica Claude
}

class OpenAIProvider implements IAIProvider {
    // Implementação específica OpenAI
}
```

### FASE 2: SISTEMA DE PROMPTS

**2.1 Templates Estruturados**
```json
{
  "client_data_extraction": {
    "system_prompt": "Você é um especialista em extração de dados empresariais de documentos fiscais brasileiros.",
    "user_prompt": "Extraia os seguintes dados do documento: CNPJ, Razão Social, Nome Fantasia, Inscrição Estadual, endereço completo, telefone, email. Retorne APENAS um JSON válido com os campos: cnpj, razao_social, nome_fantasia, ie, endereco{logradouro, numero, complemento, bairro, cidade, uf, cep}, contatos{telefone, email}",
    "expected_format": "json",
    "validation_schema": "client_data_schema.json"
  },
  "address_parsing": {
    "system_prompt": "Você é um especialista em padronização de endereços brasileiros.",
    "user_prompt": "Padronize este endereço brasileiro: {address_text}. Retorne JSON com: logradouro, numero, complemento, bairro, cidade, uf, cep",
    "expected_format": "json",
    "validation_schema": "address_schema.json"
  }
}
```

**2.2 Validação de Schema**
```php
class ResponseValidator {
    public function validateClientData(array $data): ValidationResult {
        $required = ['cnpj', 'razao_social', 'endereco'];
        $schema = [
            'cnpj' => ['pattern' => '/\d{2}\.\d{3}\.\d{3}\/\d{4}\-\d{2}/'],
            'endereco' => ['required' => ['logradouro', 'cidade', 'uf']]
        ];
        // Lógica de validação
    }
}
```

### FASE 3: INTEGRAÇÃO COM INTERFACE

**3.1 JavaScript Frontend**
```javascript
class AIIntegration {
    constructor(config) {
        this.apiEndpoint = config.endpoint;
        this.fallbackMode = false;
    }

    async extractClientData(files) {
        try {
            const formData = new FormData();
            files.forEach(file => formData.append('documents[]', file));

            const response = await fetch('/api/ai/extract-client-data', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            return this.processAIResponse(result);

        } catch (error) {
            return this.handleAIError(error);
        }
    }

    processAIResponse(response) {
        if (response.success) {
            return {
                success: true,
                data: response.extracted_data,
                confidence: response.confidence
            };
        }
        throw new Error(response.error);
    }

    handleAIError(error) {
        console.error('AI Integration Error:', error);
        this.fallbackMode = true;
        return {
            success: false,
            error: error.message,
            fallback_required: true
        };
    }
}
```

**3.2 Backend API Endpoints**
```php
// api/ai/extract-client-data.php
class AIExtractionController {
    private $aiService;

    public function __construct() {
        $this->aiService = new AIService(new ClaudeProvider());
    }

    public function extractClientData() {
        try {
            $files = $this->processUploadedFiles();
            $extractedData = $this->aiService->extractClientData($files);

            return $this->jsonResponse([
                'success' => true,
                'extracted_data' => $extractedData,
                'confidence' => $this->calculateConfidence($extractedData)
            ]);

        } catch (Exception $e) {
            return $this->jsonError($e->getMessage());
        }
    }

    private function calculateConfidence($data): float {
        // Algoritmo para calcular confiança baseado em:
        // - Campos obrigatórios preenchidos
        // - Formato válido dos dados (CNPJ, CEP, etc.)
        // - Consistência entre campos
    }
}
```

### FASE 4: CASOS DE USO ESPECÍFICOS

**4.1 Extração de Dados Cadastrais**
```php
class ClientDataExtractor {
    public function extractFromDocument(string $documentContent): ClientData {
        $prompt = $this->buildExtractionPrompt($documentContent);
        $response = $this->aiProvider->query($prompt);

        $parsedData = json_decode($response, true);
        $validatedData = $this->validator->validateClientData($parsedData);

        if (!$validatedData->isValid()) {
            throw new DataExtractionException($validatedData->getErrors());
        }

        return new ClientData($validatedData->getData());
    }

    private function buildExtractionPrompt(string $content): string {
        return sprintf(
            "%s\n\nDocumento:\n%s\n\nResponda apenas com JSON válido.",
            $this->promptTemplates['client_data_extraction']['user_prompt'],
            $content
        );
    }
}
```

**4.2 Processamento de Múltiplos Documentos**
```php
class MultiDocumentProcessor {
    public function processDocuments(array $files): array {
        $results = [];

        foreach ($files as $file) {
            try {
                $content = $this->extractContent($file);
                $data = $this->aiService->extractClientData($content);

                $results[] = [
                    'filename' => $file->getClientOriginalName(),
                    'success' => true,
                    'data' => $data
                ];

            } catch (Exception $e) {
                $results[] = [
                    'filename' => $file->getClientOriginalName(),
                    'success' => false,
                    'error' => $e->getMessage()
                ];
            }
        }

        return $this->consolidateResults($results);
    }

    private function consolidateResults(array $results): array {
        // Lógica para consolidar dados de múltiplos documentos
        // Priorizar dados mais recentes ou com maior confiança
    }
}
```

## SISTEMA DE FALLBACK

### ESTRATÉGIAS DE RECUPERAÇÃO

**1. Fallback por Provider**
```php
class AIServiceWithFallback {
    private $providers = [];

    public function extractData(string $content): array {
        foreach ($this->providers as $provider) {
            try {
                if (!$provider->isAvailable()) continue;

                $result = $provider->extractClientData($content);
                if ($this->isResultValid($result)) {
                    return $result;
                }

            } catch (Exception $e) {
                $this->logProviderError($provider, $e);
                continue;
            }
        }

        throw new NoAvailableProviderException();
    }
}
```

**2. Cache para Reduzir Chamadas**
```php
class CachedAIService {
    private $cache;
    private $cacheTimeout = 3600; // 1 hora

    public function extractClientData(string $content): array {
        $cacheKey = 'ai_extract_' . md5($content);

        if ($cached = $this->cache->get($cacheKey)) {
            return $cached;
        }

        $result = $this->aiProvider->extractClientData($content);
        $this->cache->set($cacheKey, $result, $this->cacheTimeout);

        return $result;
    }
}
```

**3. Mode de Operação Offline**
```php
class OfflineModeHandler {
    public function handleOfflineMode(): array {
        return [
            'offline_mode' => true,
            'message' => 'Integração IA indisponível. Por favor, preencha os dados manualmente.',
            'form_fields' => $this->getEmptyFormFields(),
            'manual_entry_enabled' => true
        ];
    }
}
```

## INTERFACE DE USUÁRIO

### FLUXO DE INTERAÇÃO

**1. Upload de Documentos**
```javascript
// Frontend: Área de upload com drag & drop
class DocumentUploadArea {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.setupDragAndDrop();
        this.setupFileInput();
    }

    setupDragAndDrop() {
        this.container.addEventListener('drop', (e) => {
            e.preventDefault();
            const files = Array.from(e.dataTransfer.files);
            this.processFiles(files);
        });
    }

    async processFiles(files) {
        this.showLoadingState();

        try {
            const aiService = new AIIntegration();
            const result = await aiService.extractClientData(files);

            if (result.success) {
                this.populateForm(result.data);
                this.showSuccessMessage(result.confidence);
            } else {
                this.showFallbackOptions(result.error);
            }

        } catch (error) {
            this.showManualEntryForm();
        }
    }
}
```

**2. Feedback Visual**
```css
.ai-processing {
    position: relative;
    opacity: 0.7;
}

.ai-processing::after {
    content: "Processando com IA...";
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: rgba(0,0,0,0.8);
    color: white;
    padding: 10px;
    border-radius: 5px;
}

.ai-success {
    border: 2px solid #28a745;
    background-color: #d4edda;
}

.ai-confidence {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.8em;
    margin-left: 10px;
}

.confidence-high { background: #28a745; color: white; }
.confidence-medium { background: #ffc107; color: black; }
.confidence-low { background: #dc3545; color: white; }
```

## MONITORAMENTO E LOGS

### SISTEMA DE MÉTRICAS

**1. Logging de Performance**
```php
class AIMetricsLogger {
    public function logRequest(string $provider, float $duration, bool $success): void {
        $this->database->insert('ai_requests', [
            'provider' => $provider,
            'duration_ms' => $duration * 1000,
            'success' => $success,
            'timestamp' => now(),
            'cost_estimate' => $this->calculateCost($provider, $duration)
        ]);
    }

    public function getSuccessRate(string $provider, int $days = 7): float {
        // Calcular taxa de sucesso dos últimos N dias
    }

    public function getCostReport(int $month, int $year): array {
        // Relatório de custos por mês
    }
}
```

**2. Dashboard de Monitoramento**
```php
class AIDashboard {
    public function getMetrics(): array {
        return [
            'requests_today' => $this->metricsLogger->getRequestsCount(1),
            'success_rate_7d' => $this->metricsLogger->getSuccessRate('claude', 7),
            'avg_response_time' => $this->metricsLogger->getAvgResponseTime(7),
            'cost_this_month' => $this->metricsLogger->getCostReport(date('n'), date('Y')),
            'popular_use_cases' => $this->getPopularUseCases()
        ];
    }
}
```

## SEGURANÇA E PRIVACIDADE

### PROTEÇÃO DE DADOS

**1. Sanitização de Documentos**
```php
class DocumentSanitizer {
    public function sanitizeBeforeAI(string $content): string {
        // Remover informações sensíveis antes de enviar para IA
        $patterns = [
            '/\b\d{3}\.\d{3}\.\d{3}-\d{2}\b/' => '[CPF_REMOVIDO]',
            '/\bsenha\s*:\s*\w+/i' => '[SENHA_REMOVIDA]',
            '/\btoken\s*:\s*\w+/i' => '[TOKEN_REMOVIDO]'
        ];

        return preg_replace(array_keys($patterns), array_values($patterns), $content);
    }
}
```

**2. Não Armazenamento de Conteúdo**
```php
class PrivacyCompliantAI {
    public function processDocument(string $content): array {
        // Processar sem armazenar conteúdo original
        $result = $this->aiProvider->extract($content);

        // Log apenas metadados, nunca conteúdo
        $this->logger->info('Document processed', [
            'size_bytes' => strlen($content),
            'success' => true,
            'fields_extracted' => count($result)
        ]);

        return $result;
    }
}
```

## TESTES E VALIDAÇÃO

### ESTRATÉGIA DE TESTES

**1. Documentos de Teste**
```php
class AITestSuite {
    private $testDocuments = [
        'cadastral_completo.pdf' => [
            'expected_cnpj' => '12.345.678/0001-99',
            'expected_razao_social' => 'EMPRESA TESTE LTDA',
            'confidence_threshold' => 0.9
        ],
        'cadastral_incompleto.pdf' => [
            'expected_partial' => true,
            'required_fields' => ['cnpj', 'razao_social'],
            'confidence_threshold' => 0.7
        ]
    ];

    public function runExtractionTests(): TestResults {
        // Executar testes contra documentos conhecidos
    }
}
```

## CONCLUSÃO TÉCNICA

**VIABILIDADE:** ✅ **ALTA** - Tecnologia madura e APIs disponíveis
**COMPLEXIDADE:** 🔶 **MÉDIA** - Requer integração cuidadosa e sistema de fallback
**DEPENDÊNCIAS:** Claude API ou OpenAI API + Sistema de cache + Validação robusta
**BENEFÍCIOS:** Automação significativa na entrada de dados, redução de erros humanos
**RISCOS PRINCIPAIS:** Custos de API, dependência externa, precisão variável
**MITIGAÇÃO:** Sistema de fallback robusto, cache inteligente, múltiplos provedores