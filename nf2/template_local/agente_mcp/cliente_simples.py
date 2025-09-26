#!/usr/bin/env python3
"""
Cliente MCP minimalista - apenas o essencial
"""
import subprocess
import json
import os
from config_loader import get_config

class ClienteMCP:
    def __init__(self, base_dir=None, sessao_id=None):
        """Inicia o servidor MCP como processo filho"""
        # Carregar configurações
        self.config = get_config()
        
        # Diretório base (usa config ou padrão)
        if base_dir is None:
            base_dir = self.config.get_diretorio_base()
        
        self.base_dir = base_dir
        self.sessao_id = sessao_id  # Identificador da sessão
        
        # Caminho para o servidor (da configuração)
        servidor = self.config.get_servidor_path()
        
        # Criar processo do servidor
        # Usar caminho do node da configuração
        node_path = self.config.get_node_path()
        self.process = subprocess.Popen(
            [node_path, servidor],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={'MCP_BASE_DIR': base_dir}
        )
        
        self.id_requisicao = 0
        
        # Inicializar protocolo
        self._inicializar()
    
    def _inicializar(self):
        """Handshake inicial com o servidor"""
        client_info = {"name": "cliente-simples", "version": "1.0"}
        if self.sessao_id:
            client_info["sessionId"] = self.sessao_id
        
        self._enviar({
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "0.1.0",
                "capabilities": {},
                "clientInfo": client_info
            },
            "id": self._proximo_id()
        })
    
    def _proximo_id(self):
        """Gera próximo ID para requisição"""
        self.id_requisicao += 1
        return self.id_requisicao
    
    def _enviar(self, requisicao):
        """Envia requisição e retorna resposta"""
        # Enviar
        self.process.stdin.write(json.dumps(requisicao) + '\n')
        self.process.stdin.flush()
        
        # Receber
        resposta = json.loads(self.process.stdout.readline())
        
        # Retornar só o que importa
        if 'result' in resposta:
            conteudo = resposta['result'].get('content', [])
            if conteudo:
                return conteudo[0].get('text', '')
        elif 'error' in resposta:
            return f"Erro: {resposta['error']}"
        return None
    
    def _chamar_ferramenta(self, ferramenta, argumentos):
        """Monta e envia chamada de ferramenta"""
        return self._enviar({
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": ferramenta,
                "arguments": argumentos
            },
            "id": self._proximo_id()
        })
    
    # === INTERFACE GENÉRICA ===
    
    def executar_tool(self, tool_name, **kwargs):
        """Executa uma tool genérica usando o nome real do servidor"""
        # Se receber um alias, converte para nome real
        nome_real = self.config.get_tool_name(tool_name) or tool_name
        
        # Conversão opcional de caminhos (apenas se configurado)
        if self.config.get_config('sistema.converter_caminhos'):
            if 'path' in kwargs and not os.path.isabs(kwargs['path']):
                if kwargs['path'] == ".":
                    kwargs['path'] = self.base_dir
                else:
                    kwargs['path'] = os.path.join(self.base_dir, kwargs['path'])
        
        return self._chamar_ferramenta(nome_real, kwargs)
    
    def fechar(self):
        """Encerra o servidor"""
        self.process.terminate()
        self.process.wait()


# === USO DIRETO ===
if __name__ == "__main__":
    # Criar cliente
    cliente = ClienteMCP()
    
    print("Cliente MCP Simples")
    print("-" * 40)
    
    # Loop interativo
    while True:
        comando = input("\n> ").strip().split(maxsplit=2)
        
        if not comando:
            continue
        
        acao = comando[0].lower()
        
        try:
            if acao == "sair":
                break
            
            elif acao in ["read_file", "ler"] and len(comando) >= 2:
                resultado = cliente.executar_tool("read_file", path=comando[1])
                print(resultado)
            
            elif acao in ["write_file", "escrever"] and len(comando) >= 3:
                resultado = cliente.executar_tool("write_file", path=comando[1], content=comando[2])
                print(resultado)
            
            elif acao in ["list_files", "listar"]:
                pasta = comando[1] if len(comando) > 1 else "."
                resultado = cliente.executar_tool("list_files", path=pasta)
                print(resultado)
            
            elif acao in ["delete_file", "deletar"] and len(comando) >= 2:
                resultado = cliente.executar_tool("delete_file", path=comando[1])
                print(resultado)
            
            elif acao in ["search_files", "procurar"] and len(comando) >= 2:
                padrao = comando[1]
                conteudo = comando[2] if len(comando) > 2 else None
                args = {"pattern": padrao, "path": "."}
                if conteudo:
                    args["content"] = conteudo
                resultado = cliente.executar_tool("search_files", **args)
                print(resultado)
            
            elif acao == "ajuda":
                print("""
Comandos disponíveis:
  read_file <arquivo>          - Lê conteúdo do arquivo
  write_file <arquivo> <texto> - Escreve texto no arquivo
  list_files [pasta]           - Lista arquivos
  delete_file <arquivo>        - Deleta arquivo ou pasta
  search_files <padrão> [texto]- Procura arquivos
  ajuda                        - Mostra esta ajuda
  sair                         - Encerra o cliente
                """)
            
            else:
                print("Comando não reconhecido. Digite 'ajuda' para ver os comandos.")
        
        except Exception as e:
            print(f"Erro: {e}")
    
    # Fechar cliente
    cliente.fechar()
    print("\nCliente encerrado.")