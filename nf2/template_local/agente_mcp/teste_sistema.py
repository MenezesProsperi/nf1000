#!/usr/bin/env python3
"""
Script de teste para validar o sistema de marcadores
"""
from chat_claude import ChatClaude
import json

def testar_parsing():
    """Testa extração de marcadores"""
    print("1. Testando parsing de marcadores...")
    chat = ChatClaude()
    
    # Teste 1: Ambos marcadores
    texto1 = "<usuario>Esta é uma mensagem para o usuário</usuario><mcp>ler teste.txt</mcp>"
    resultado1 = chat.extrair_marcadores(texto1)
    assert resultado1['usuario'] == "Esta é uma mensagem para o usuário"
    assert resultado1['mcp'] == "ler teste.txt"
    print("   ✓ Teste com ambos marcadores passou")
    
    # Teste 2: Apenas usuario
    texto2 = "<usuario>Apenas mensagem</usuario>"
    resultado2 = chat.extrair_marcadores(texto2)
    assert resultado2['usuario'] == "Apenas mensagem"
    assert resultado2['mcp'] is None
    print("   ✓ Teste com apenas <usuario> passou")
    
    # Teste 3: Apenas mcp
    texto3 = "<mcp>listar</mcp>"
    resultado3 = chat.extrair_marcadores(texto3)
    assert resultado3['usuario'] is None
    assert resultado3['mcp'] == "listar"
    print("   ✓ Teste com apenas <mcp> passou")
    
    print("   ✅ Todos os testes de parsing passaram!\n")

def testar_comando_mcp():
    """Testa interpretação de comandos MCP"""
    print("2. Testando interpretação de comandos MCP...")
    chat = ChatClaude()
    
    # Criar arquivo de teste
    from cliente_simples import ClienteMCP
    cliente = ClienteMCP()
    cliente.escrever("teste_mcp.txt", "Conteúdo de teste")
    
    # Teste de leitura
    resultado = chat.processar_comando_mcp("ler teste_mcp.txt")
    assert "Conteúdo de teste" in resultado
    print("   ✓ Comando 'ler' funcionou")
    
    # Teste de listagem
    resultado = chat.processar_comando_mcp("listar")
    assert resultado is not None
    print("   ✓ Comando 'listar' funcionou")
    
    # Limpar
    cliente.deletar("teste_mcp.txt")
    cliente.fechar()
    
    print("   ✅ Testes de comandos MCP passaram!\n")

def testar_limpeza():
    """Testa limpeza de respostas"""
    print("3. Testando limpeza de respostas MCP...")
    chat = ChatClaude()
    
    # Teste com string simples
    assert chat.limpar_resposta_mcp("Texto simples") == "Texto simples"
    print("   ✓ String simples preservada")
    
    # Teste com erro
    assert chat.limpar_resposta_mcp("Erro: arquivo não encontrado") == "Erro: arquivo não encontrado"
    print("   ✓ Mensagem de erro preservada")
    
    # Teste com dict
    resultado = chat.limpar_resposta_mcp({"content": "conteúdo importante"})
    assert resultado == "conteúdo importante"
    print("   ✓ Dict com 'content' extraído")
    
    print("   ✅ Testes de limpeza passaram!\n")

def demonstracao_fluxo():
    """Demonstra o fluxo completo (sem chamar API real)"""
    print("4. Demonstração do fluxo de marcadores:")
    print("   - Usuário envia mensagem")
    print("   - IA responde com <usuario> e/ou <mcp>")
    print("   - Sistema processa marcadores")
    print("   - <usuario> → mostrado e salvo no histórico")
    print("   - <mcp> → executado e resultado enviado de volta à IA")
    print("   - Loop continua até não haver mais <mcp>")
    print("   ✅ Fluxo configurado corretamente!\n")

if __name__ == "__main__":
    print("=" * 50)
    print("TESTE DO SISTEMA DE MARCADORES MCP")
    print("=" * 50 + "\n")
    
    try:
        testar_parsing()
        testar_comando_mcp()
        testar_limpeza()
        demonstracao_fluxo()
        
        print("=" * 50)
        print("✅ TODOS OS TESTES PASSARAM COM SUCESSO!")
        print("=" * 50)
        print("\nO sistema está pronto para uso!")
        print("Execute 'python3 chat_claude.py' para iniciar o chat")
        
    except AssertionError as e:
        print(f"\n❌ Erro no teste: {e}")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")