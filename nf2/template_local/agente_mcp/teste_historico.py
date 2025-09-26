#!/usr/bin/env python3
"""
Teste para verificar que apenas conteúdo de <usuario> vai para o histórico
"""
import json
from pathlib import Path

def verificar_historico():
    """Verifica conteúdo do histórico"""
    historico_file = Path('historico.json')
    
    if not historico_file.exists():
        print("❌ Arquivo histórico não existe")
        return False
    
    with open(historico_file, 'r') as f:
        historico = json.load(f)
    
    print(f"Histórico tem {len(historico)} entradas\n")
    
    erros = []
    for i, entrada in enumerate(historico):
        print(f"Entrada {i+1}:")
        print(f"  Usuário: {entrada['usuario']}")
        print(f"  Claude: {entrada['claude'][:100]}..." if len(entrada['claude']) > 100 else f"  Claude: {entrada['claude']}")
        
        # Verificar se há marcadores no histórico (não deveria ter)
        if '<mcp>' in entrada['claude'] or '</mcp>' in entrada['claude']:
            erros.append(f"Entrada {i+1} contém marcadores <mcp>")
        
        if '<contexto-mcp>' in entrada['claude'] or '</contexto-mcp>' in entrada['claude']:
            erros.append(f"Entrada {i+1} contém marcadores <contexto-mcp>")
        
        print()
    
    if erros:
        print("❌ PROBLEMAS ENCONTRADOS:")
        for erro in erros:
            print(f"  - {erro}")
        return False
    else:
        print("✅ Histórico está correto - sem marcadores MCP!")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("VERIFICAÇÃO DO HISTÓRICO")
    print("=" * 60 + "\n")
    
    if verificar_historico():
        print("\n✅ TESTE PASSOU: Histórico não contém marcadores MCP")
    else:
        print("\n❌ TESTE FALHOU: Marcadores MCP encontrados no histórico")
        print("\nNOTA: Apenas conteúdo entre <usuario></usuario> deve ser salvo")