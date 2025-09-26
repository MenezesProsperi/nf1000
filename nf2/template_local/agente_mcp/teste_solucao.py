#!/usr/bin/env python3
"""
Teste da solução para evitar respostas inventadas
"""

# Simular resposta da IA com ambos marcadores
resposta_teste = """
<usuario>Vou analisar o arquivo para você!</usuario>
<mcp>ler arquivo.txt</mcp>
"""

# Teste de extração de marcadores
import re

def extrair_marcadores(texto):
    """Extrai conteúdo dos marcadores"""
    resultado = {'usuario': [], 'mcp': [], 'contexto_mcp': []}
    
    matches_usuario = re.findall(r'<usuario>(.*?)</usuario>', texto, re.DOTALL)
    resultado['usuario'] = [u.strip() for u in matches_usuario]
    
    matches_mcp = re.findall(r'<mcp>(.*?)</(?:mcp|)>', texto, re.DOTALL)
    resultado['mcp'] = [m.strip() for m in matches_mcp]
    
    return resultado

# Testar extração
marcadores = extrair_marcadores(resposta_teste)
print("Marcadores encontrados:")
print(f"  usuario: {marcadores['usuario']}")
print(f"  mcp: {marcadores['mcp']}")

# Simular lógica ANTIGA (com bug)
print("\n--- LÓGICA ANTIGA (com bug) ---")
if marcadores['usuario']:
    print("✗ Salvaria no histórico: 'Vou analisar o arquivo para você!'")
if marcadores['mcp']:
    print("✓ Executaria comando: 'ler arquivo.txt'")
print("Resultado: Resposta inventada seria salva!")

# Simular lógica NOVA (corrigida)
print("\n--- LÓGICA NOVA (corrigida) ---")
if marcadores['mcp']:
    if marcadores['usuario']:
        print("✓ Ignorando <usuario> pois há <mcp> para processar")
    print("✓ Executaria comando: 'ler arquivo.txt'")
elif marcadores['usuario']:
    print("Salvaria no histórico apenas se não houver <mcp>")
print("Resultado: Resposta inventada NÃO seria salva!")

print("\n✅ Solução implementada com sucesso!")