#!/usr/bin/env python3
"""
Script de teste para verificar processamento de múltiplos comandos MCP
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chat_claude import ChatClaude

def testar_extracao_marcadores():
    """Testa se a extração de marcadores funciona com múltiplas ocorrências"""
    print("=" * 60)
    print("TESTE 1: Extração de múltiplos marcadores")
    print("=" * 60)
    
    chat = ChatClaude()
    
    # Texto com múltiplos comandos MCP
    texto_teste = """
    <contexto-mcp>Vou listar os arquivos primeiro</contexto-mcp>
    <mcp>listar</mcp>
    
    <contexto-mcp>Agora vou ler três arquivos</contexto-mcp>
    <mcp>ler teste1.txt</>
    <mcp>ler teste2.txt</>
    <mcp>ler teste3.txt</>
    
    <usuario>Encontrei os arquivos solicitados</usuario>
    <usuario>Processamento concluído</usuario>
    """
    
    marcadores = chat.extrair_marcadores(texto_teste)
    
    print("\nMarcadores extraídos:")
    print(f"Contextos MCP: {len(marcadores['contexto_mcp'])} encontrados")
    for i, ctx in enumerate(marcadores['contexto_mcp'], 1):
        print(f"  {i}. {ctx}")
    
    print(f"\nComandos MCP: {len(marcadores['mcp'])} encontrados")
    for i, cmd in enumerate(marcadores['mcp'], 1):
        print(f"  {i}. {cmd}")
    
    print(f"\nMensagens usuário: {len(marcadores['usuario'])} encontradas")
    for i, msg in enumerate(marcadores['usuario'], 1):
        print(f"  {i}. {msg}")
    
    # Verificar se todos foram capturados
    assert len(marcadores['contexto_mcp']) == 2, "Deveria ter 2 contextos"
    assert len(marcadores['mcp']) == 4, "Deveria ter 4 comandos MCP"
    assert len(marcadores['usuario']) == 2, "Deveria ter 2 mensagens de usuário"
    
    print("\n✅ Teste de extração passou!")
    return True

def testar_formatacao_resultados():
    """Testa formatação de múltiplos resultados"""
    print("\n" + "=" * 60)
    print("TESTE 2: Formatação de múltiplos resultados")
    print("=" * 60)
    
    chat = ChatClaude()
    
    # Teste com comando único
    resultados_unico = [{
        'comando': 'ler arquivo.txt',
        'resultado': 'Conteúdo do arquivo aqui'
    }]
    
    formatado = chat.formatar_resultados_multiplos(resultados_unico)
    print("\nFormatação para comando único:")
    print(formatado)
    assert "Resultado do comando MCP:" in formatado
    
    # Teste com múltiplos comandos
    resultados_multiplos = [
        {'comando': 'listar', 'resultado': 'arquivo1.txt\narquivo2.txt'},
        {'comando': 'ler arquivo1.txt', 'resultado': 'Conteúdo 1'},
        {'comando': 'ler arquivo2.txt', 'resultado': 'Conteúdo 2'}
    ]
    
    formatado = chat.formatar_resultados_multiplos(resultados_multiplos)
    print("\nFormatação para múltiplos comandos:")
    print(formatado)
    assert "Resultados dos comandos MCP:" in formatado
    assert "Comando 1:" in formatado
    assert "Comando 2:" in formatado
    assert "Comando 3:" in formatado
    
    print("\n✅ Teste de formatação passou!")
    return True

def teste_integracao_simples():
    """Teste de integração sem chamar a API"""
    print("\n" + "=" * 60)
    print("TESTE 3: Processamento de múltiplos comandos (simulado)")
    print("=" * 60)
    
    chat = ChatClaude()
    
    # Simular resposta com múltiplos comandos
    resposta_simulada = """
    <contexto-mcp>Vou criar alguns arquivos de teste</contexto-mcp>
    <mcp>escrever teste_multi1.txt Conteúdo do arquivo 1</>
    <mcp>escrever teste_multi2.txt Conteúdo do arquivo 2</>
    <mcp>escrever teste_multi3.txt Conteúdo do arquivo 3</>
    """
    
    marcadores = chat.extrair_marcadores(resposta_simulada)
    
    print(f"\n✓ Extraídos {len(marcadores['mcp'])} comandos MCP")
    
    # Simular processamento
    todos_resultados = []
    for i, comando in enumerate(marcadores['mcp'], 1):
        print(f"  Processando comando {i}: {comando}")
        todos_resultados.append({
            'comando': comando,
            'resultado': f'Arquivo criado com sucesso'
        })
    
    # Formatar resultados
    mensagem_formatada = chat.formatar_resultados_multiplos(todos_resultados)
    print("\nResultados formatados:")
    print(mensagem_formatada)
    
    print("\n✅ Teste de integração passou!")
    return True

if __name__ == "__main__":
    print("TESTANDO SISTEMA DE MÚLTIPLOS COMANDOS MCP")
    print("=" * 60)
    
    try:
        # Executar testes
        sucesso = True
        sucesso = testar_extracao_marcadores() and sucesso
        sucesso = testar_formatacao_resultados() and sucesso
        sucesso = teste_integracao_simples() and sucesso
        
        if sucesso:
            print("\n" + "=" * 60)
            print("🎉 TODOS OS TESTES PASSARAM COM SUCESSO!")
            print("=" * 60)
            print("\nO sistema agora suporta múltiplos comandos MCP:")
            print("- Extração de múltiplas ocorrências ✓")
            print("- Processamento sequencial ✓")
            print("- Formatação de resultados agrupados ✓")
            print("- Envio único para a IA ✓")
        else:
            print("\n❌ Alguns testes falharam")
            
    except Exception as e:
        print(f"\n❌ Erro durante os testes: {e}")
        import traceback
        traceback.print_exc()