# Sistema de Emissão de Notas Fiscais Eletrônicas (NFe)

Sistema completo para emissão de NFe 4.00 integrado com SEFAZ, desenvolvido em PHP.

## 🚀 Características

- ✅ **Emissão NFe 4.00**: Compatível com a versão mais recente do layout
- ✅ **Sistema Automático**: Monitora pasta e processa arquivos automaticamente
- ✅ **Ambientes**: Suporta Produção e Homologação
- ✅ **Validado**: Testado e aprovado com notas reais emitidas
- ✅ **Modular**: Arquitetura limpa e extensível

## 📁 Estrutura do Projeto

```
nf/
├── sistema_automatico/     # Sistema automático de processamento
│   ├── XMLGenerator.php    # Gerador de XML baseado em modelos validados
│   ├── TextParser.php      # Parser inteligente de arquivos
│   ├── nfe_watcher.php     # Monitor automático
│   ├── config.php          # Configurações do sistema
│   └── testar_homologacao.php  # Script de teste
│
├── notas_modelo/          # XMLs de produção que funcionaram
│   ├── NFe_4003_PRODUCAO_autorizada.xml
│   └── NFe_4005_REMESSA_PRODUCAO_autorizada.xml
│
├── nf2/                   # Sistema anterior (referência)
│   └── NFEs_PRODUCAO/     # Notas emitidas em produção
│
└── planejamento/          # Documentação do projeto
```

## 🔧 Instalação

### Pré-requisitos

- PHP 8.0+
- Composer
- Extensões PHP: soap, mbstring, xml, openssl, curl, dom

### Passos

1. Clone o repositório:
```bash
git clone [url-do-repositorio]
cd nf
```

2. Instale as dependências:
```bash
cd sistema_automatico
composer install
```

3. Configure o certificado digital:
   - Copie seu arquivo `.pfx` para `sistema_automatico/certificado.pfx`
   - Ajuste a senha em `config.php`

4. Configure o ambiente:
   - Edite `sistema_automatico/config.php`
   - Defina `'ambiente' => 2` para homologação (teste)
   - Defina `'ambiente' => 1` para produção (real)

## 🎯 Como Usar

### Sistema Automático

1. Inicie o monitor:
```bash
cd sistema_automatico
php nfe_watcher.php
```

2. Coloque arquivos `.txt` na pasta `input/` com os dados da NFe

3. O sistema processará automaticamente e gerará:
   - XML assinado em `output/`
   - Logs em `logs/`
   - Arquivo processado em `processed/`

### Teste em Homologação

```bash
cd sistema_automatico
php testar_homologacao.php
```

### Formato do Arquivo de Entrada

```text
# DADOS DA NOTA
numero_nfe: 5001
serie: 1
natureza_operacao: Venda de mercadoria

# DADOS DO CLIENTE
cliente_nome: EMPRESA EXEMPLO LTDA
cliente_cnpj: 12345678000190
cliente_endereco: RUA TESTE
cliente_numero: 123
cliente_bairro: CENTRO
cliente_cidade: SAO PAULO
cliente_uf: SP
cliente_cep: 01000-000

# PRODUTOS
produto_codigo: PROD-001
produto_descricao: PRODUTO TESTE
produto_ncm: 32089010
produto_quantidade: 10
produto_valor_unitario: 100.00
```

## 📊 Status do Sistema

- ✅ **Produção**: Notas reais emitidas com sucesso
- ✅ **Homologação**: Testado e aprovado
- ✅ **Certificado Digital**: Válido até 19/09/2026
- ✅ **WebService SEFAZ-SP**: Integrado e funcionando

## 🔒 Segurança

- **NUNCA** versione certificados digitais
- **SEMPRE** use o `.gitignore` fornecido
- **PROTEJA** senhas e dados sensíveis
- **VALIDE** dados antes de enviar ao SEFAZ

## 📈 Histórico de Emissões

- NFe 4003: Venda à ordem - R$ 19.999,98 (Autorizada)
- NFe 4005: Remessa por conta e ordem - R$ 19.999,98 (Autorizada)
- Múltiplas cartas de correção emitidas com sucesso

## 🛠️ Tecnologias Utilizadas

- **PHP 8.3**: Linguagem principal
- **NFePHP**: Biblioteca para comunicação com SEFAZ
- **Composer**: Gerenciamento de dependências
- **XML Digital Signature**: Assinatura digital dos XMLs

## 📚 Documentação

- [Manual NFe 4.00](http://www.nfe.fazenda.gov.br/portal/principal.aspx)
- [NFePHP Documentation](https://github.com/nfephp-org/sped-nfe)
- Documentação interna em `/planejamento/`

## 👤 Dados do Emitente

**MP COMERCIO DE TINTAS EPOXI LTDA**
- CNPJ: 14.674.829/0001-84
- IE: 118.563.285.111
- Regime: Simples Nacional
- Endereço: Rua Siqueira Bueno, 1326 - Mooca - São Paulo/SP

## ⚠️ Avisos Importantes

1. Este sistema emite notas fiscais REAIS quando em produção
2. Sempre teste em homologação antes de usar em produção
3. Mantenha backups dos XMLs autorizados
4. Acompanhe mudanças na legislação fiscal

## 📝 Licença

Sistema proprietário - Todos os direitos reservados

## 🆘 Suporte

Em caso de dúvidas, consulte:
- Logs detalhados em `sistema_automatico/logs/`
- XMLs de exemplo em `notas_modelo/`
- Documentação em `planejamento/`

---

**Última atualização:** 26/09/2025  
**Versão:** 2.0  
**Status:** ✅ Operacional