#!/usr/bin/env python3
"""
Cliente de teste para o servidor MCP de arquivos.
Demonstra como conectar e usar o servidor via JSON-RPC.
"""

import subprocess
import json
import sys
import time

class MCPClient:
    def __init__(self, server_path='dist/index.js', base_dir='.'):
        """Inicializa o cliente MCP."""
        self.process = subprocess.Popen(
            ['/home/andre/.nvm/versions/node/v22.19.0/bin/node', server_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={'MCP_BASE_DIR': base_dir}
        )
        self.request_id = 0
        time.sleep(1)  # Aguardar servidor inicializar
        
        # Inicializar conexão
        self._initialize()
    
    def _initialize(self):
        """Envia mensagem de inicialização."""
        request = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "0.1.0",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            },
            "id": self._next_id()
        }
        response = self._send_request(request)
        print(f"Servidor inicializado: {response.get('result', {}).get('serverInfo')}")
    
    def _next_id(self):
        """Gera próximo ID de requisição."""
        self.request_id += 1
        return self.request_id
    
    def _send_request(self, request):
        """Envia requisição e retorna resposta."""
        request_str = json.dumps(request)
        print(f"\n→ Enviando: {request['method']}")
        
        self.process.stdin.write(request_str + '\n')
        self.process.stdin.flush()
        
        # Ler resposta
        response_line = self.process.stdout.readline()
        if response_line:
            response = json.loads(response_line)
            if 'error' in response:
                print(f"❌ Erro: {response['error']}")
            return response
        return None
    
    def list_tools(self):
        """Lista ferramentas disponíveis."""
        request = {
            "jsonrpc": "2.0",
            "method": "tools/list",
            "params": {},
            "id": self._next_id()
        }
        response = self._send_request(request)
        if response and 'result' in response:
            tools = response['result'].get('tools', [])
            print("\n📋 Ferramentas disponíveis:")
            for tool in tools:
                print(f"  • {tool['name']}: {tool['description']}")
            return tools
        return []
    
    def call_tool(self, tool_name, arguments):
        """Chama uma ferramenta."""
        request = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            },
            "id": self._next_id()
        }
        response = self._send_request(request)
        if response and 'result' in response:
            content = response['result'].get('content', [])
            if content and len(content) > 0:
                print(f"✅ Resultado: {content[0].get('text', '')}")
                return content[0].get('text', '')
        return None
    
    def close(self):
        """Fecha conexão com servidor."""
        self.process.terminate()
        self.process.wait()

def main():
    """Executa testes do servidor MCP."""
    print("🚀 Testando servidor MCP de arquivos\n")
    
    # Criar cliente
    client = MCPClient()
    
    try:
        # Listar ferramentas
        client.list_tools()
        
        # Teste 1: Criar diretório
        print("\n\n📁 Teste 1: Criar diretório")
        client.call_tool("create_directory", {"path": "test_dir"})
        
        # Teste 2: Escrever arquivo
        print("\n📝 Teste 2: Escrever arquivo")
        client.call_tool("write_file", {
            "path": "test_dir/teste.txt",
            "content": "Olá do servidor MCP!\nEsta é uma mensagem de teste."
        })
        
        # Teste 3: Ler arquivo
        print("\n📖 Teste 3: Ler arquivo")
        content = client.call_tool("read_file", {"path": "test_dir/teste.txt"})
        
        # Teste 4: Listar arquivos
        print("\n📂 Teste 4: Listar arquivos")
        client.call_tool("list_files", {"path": "test_dir"})
        
        # Teste 5: Informações do arquivo
        print("\n📊 Teste 5: Informações do arquivo")
        client.call_tool("file_info", {"path": "test_dir/teste.txt"})
        
        # Teste 6: Buscar arquivos
        print("\n🔍 Teste 6: Buscar arquivos")
        client.call_tool("search_files", {
            "pattern": "*.txt",
            "content": "MCP"
        })
        
        # Teste 7: Deletar arquivo
        print("\n🗑️ Teste 7: Deletar arquivo")
        client.call_tool("delete_file", {"path": "test_dir/teste.txt"})
        
        # Teste 8: Deletar diretório
        print("\n🗑️ Teste 8: Deletar diretório")
        client.call_tool("delete_file", {"path": "test_dir"})
        
        print("\n\n✨ Todos os testes concluídos com sucesso!")
        
    except Exception as e:
        print(f"\n❌ Erro durante testes: {e}")
    
    finally:
        client.close()
        print("\n👋 Cliente fechado")

if __name__ == "__main__":
    main()