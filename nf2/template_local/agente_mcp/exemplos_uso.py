#!/usr/bin/env python3
"""
Exemplos de uso do cliente MCP minimalista
"""
from cliente_simples import ClienteMCP

# Criar cliente
cliente = ClienteMCP()

print("=== EXEMPLOS DE USO DO CLIENTE MCP ===\n")

# 1. LER arquivo
print("1. LENDO arquivo misterio.txt:")
conteudo = cliente.ler("misterio.txt")
print(f"   Conteúdo: {conteudo if conteudo else '[arquivo vazio]'}\n")

# 2. ESCREVER em arquivo
print("2. ESCREVENDO em teste.txt:")
resultado = cliente.escrever("teste.txt", "Olá! Este é um teste do cliente MCP minimalista.")
print(f"   {resultado}\n")

# 3. LISTAR arquivos
print("3. LISTANDO arquivos do diretório atual:")
arquivos = cliente.listar()
print(f"   {arquivos}\n")

# 4. PROCURAR arquivos
print("4. PROCURANDO arquivos .txt:")
encontrados = cliente.procurar("*.txt")
print(f"   {encontrados}\n")

# 5. LER o que escrevemos
print("5. LENDO o arquivo que criamos:")
novo_conteudo = cliente.ler("teste.txt")
print(f"   Conteúdo: {novo_conteudo}\n")

# 6. PROCURAR por conteúdo
print("6. PROCURANDO arquivos com a palavra 'teste':")
com_palavra = cliente.procurar("*.txt", "teste")
print(f"   {com_palavra}\n")

# 7. DELETAR arquivo
print("7. DELETANDO arquivo teste.txt:")
resultado = cliente.deletar("teste.txt")
print(f"   {resultado}\n")

# Fechar cliente
cliente.fechar()
print("Cliente fechado com sucesso!")