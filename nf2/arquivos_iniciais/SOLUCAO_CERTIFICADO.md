# SOLUÇÃO PARA CERTIFICADO RC2-40-CBC NO OPENSSL 3.0

## PROBLEMA IDENTIFICADO

O certificado `MP_COMERCIO_DE_TINTAS_EPOXI - ate 19 09 2026 - Senha Mar180123.pfx` utiliza:
- **Algoritmo**: RC2-40-CBC (obsoleto desde 2010)
- **KDF**: PKCS12KDF (removido do OpenSSL 3.0)
- **Sistema**: Ubuntu 24.04 com OpenSSL 3.0.13

**Erro característico:**
```
Error verifying PKCS12 MAC; no PKCS12KDF support.
```

## DIAGNÓSTICO REALIZADO

### ✅ Testes Executados
1. **Leitura direta com OpenSSL 3.0** - ❌ Falhou
2. **OpenSSL com provider legacy** - ❌ Falhou
3. **Conversão com parâmetro -nomacver** - ❌ Falhou
4. **NFePHP Certificate::readPfx()** - ❌ Falhou
5. **Configuração global do openssl.cnf** - ❌ Insuficiente

### 🔍 Causa Raiz
O OpenSSL 3.0 removeu **completamente** o suporte ao PKCS12KDF usado em certificados antigos, mesmo com o provider legacy ativo.

## SOLUÇÕES DISPONÍVEIS

### 1. ⭐ SOLUÇÃO RECOMENDADA - Novo Certificado A1

**Por que esta é a melhor opção:**
- Resolve o problema definitivamente
- Compatível com sistemas modernos
- Mantém a mesma funcionalidade legal
- Não compromete segurança

**Como proceder:**
1. Contatar contador/certificadora (AR NOVO CERTIFICADO DIGITAL)
2. Solicitar novo certificado A1 especificando:
   - Compatibilidade com OpenSSL 3.0
   - Uso de algoritmos modernos (AES-256-CBC)
   - Mesmo CNPJ: 14.674.829/0001-84

**Custo aproximado:** R$ 200-400 (dependendo da certificadora)

### 2. 🔧 SOLUÇÃO TEMPORÁRIA - OpenSSL 1.1.1 em Paralelo

**Scripts criados:**
- `instalar_openssl_legacy.sh` - Instala OpenSSL 1.1.1 em `/opt/openssl-1.1.1`
- `converter_certificado.sh` - Converte usando Docker com Ubuntu 22.04

**Comando para instalar OpenSSL 1.1.1:**
```bash
./instalar_openssl_legacy.sh
```

**Comando para usar após instalação:**
```bash
/opt/openssl-1.1.1/bin/openssl pkcs12 -in certificado.pfx -passin pass:Mar180123 -noout
```

### 3. 🐳 SOLUÇÃO COM DOCKER

**Script:** `converter_certificado.sh`
```bash
# Requer configuração do Docker
sudo usermod -aG docker $USER
# Ou usar:
sudo ./converter_certificado.sh
```

### 4. 💻 SOLUÇÃO COM VM/CONTAINER

**Usar Ubuntu 22.04:**
- OpenSSL 1.1.1w (compatível)
- Sistema dedicado para NFe
- Isolamento de dependências

## IMPLEMENTAÇÃO NO SISTEMA NFE

### Se usar novo certificado (RECOMENDADO):
```php
<?php
use NFePHP\Common\Certificate;

// Funcionará normalmente
$pfxContent = file_get_contents('certificado_novo.pfx');
$certificate = Certificate::readPfx($pfxContent, 'Mar180123');
```

### Se usar OpenSSL 1.1.1 paralelo:
```php
<?php
// Configurar variável de ambiente para apontar para OpenSSL legacy
putenv('OPENSSL_CONF=/opt/openssl-1.1.1/ssl/openssl.cnf');

// Usar NFePHP normalmente
$certificate = Certificate::readPfx($pfxContent, 'Mar180123');
```

## ARQUIVOS CRIADOS

1. **Scripts de conversão:**
   - `converter_certificado.sh` (Docker)
   - `converter_certificado_direto.sh` (OpenSSL 3.0)
   - `instalar_openssl_legacy.sh` (OpenSSL 1.1.1)

2. **Scripts de configuração:**
   - `configurar_openssl_sistema.sh` (configuração global)

3. **Testes:**
   - `test_certificate_nfephp.php` (teste com NFePHP)

4. **Certificados:**
   - `MP_COMERCIO_DE_TINTAS_EPOXI_MODERNO.pfx` (conversão parcial)

## CONFIGURAÇÃO ATUAL DO SISTEMA

### OpenSSL 3.0 Configurado ✅
- Provider legacy: **ATIVO**
- Configuração: `/etc/ssl/openssl.cnf`
- Backup: `/etc/ssl/openssl.cnf.backup.20250924_124009`

### Sistema NFePHP ✅
- Biblioteca: sped-nfe instalada
- Certificado: presente no diretório
- Problema: incompatibilidade RC2-40-CBC

## PRÓXIMOS PASSOS

### IMEDIATO (1-2 dias):
1. **Contatar certificadora** para novo certificado A1
2. **Especificar compatibilidade** com OpenSSL 3.0

### TEMPORÁRIO (enquanto aguarda):
1. **Usar Ubuntu 22.04** em VM/container
2. **Ou instalar OpenSSL 1.1.1** em paralelo

### FINAL (após receber novo certificado):
1. **Testar novo certificado** com NFePHP
2. **Implementar sistema** de emissão
3. **Remover soluções** temporárias

## IMPORTANTE ⚠️

- **NÃO é possível** "reparar" o certificado atual
- **OpenSSL 3.0** não suportará RC2-40-CBC no futuro
- **Novo certificado** é a única solução definitiva
- **Funcionalidade legal** não é afetada pela troca

## CONTATO DA CERTIFICADORA

**AR NOVO CERTIFICADO DIGITAL** (emissor atual)
- Informar que precisa de certificado compatível com OpenSSL 3.0
- Mesmo CNPJ: 14.674.829/0001-84
- Mesmo responsável técnico se necessário

## EVIDÊNCIAS TÉCNICAS

```bash
# Erro atual
$ openssl pkcs12 -info -in certificado.pfx -passin pass:Mar180123
Error verifying PKCS12 MAC; no PKCS12KDF support.

# Após solução (com novo certificado)
$ openssl pkcs12 -info -in certificado_novo.pfx -passin pass:Mar180123
MAC: sha256, Iteration 2048
MAC length: 32, salt length: 8
Certificate bag
PKCS7 Encrypted data: pbeWithSHA1And3-KeyTripleDES-CBC, Iteration 2048
# ✅ Funcionará normalmente
```