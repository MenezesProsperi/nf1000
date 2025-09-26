#!/usr/bin/env python3
"""
Chat minimalista com Claude Sonnet
"""
import requests
import json
import os
import sys
import re
from cliente_simples import ClienteMCP

class ChatClaude:
    def __init__(self):
        """Inicializa o chat com Claude"""
        # Diretório base
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Carregar API key
        api_file = os.path.join(self.base_dir, 'api_claude.txt')
        try:
            with open(api_file, 'r') as f:
                self.api_key = f.read().strip()
        except:
            print("ERRO: Coloque sua API key no arquivo api_claude.txt")
            sys.exit(1)
        
        # URL da API
        self.url = "https://api.anthropic.com/v1/messages"
        
        # Headers para a API
        self.headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        # Cliente MCP (lazy loading)
        self.cliente_mcp = None
        
        # Mapeamento de comandos
        self.mapeamento_comandos = {
            'ler': 'ler',
            'leia': 'ler',
            'mostrar': 'ler',
            'mostre': 'ler',
            'exibir': 'ler',
            'escrever': 'escrever',
            'escreva': 'escrever',
            'criar': 'escrever',
            'crie': 'escrever',
            'salvar': 'escrever',
            'listar': 'listar',
            'liste': 'listar',
            'ls': 'listar',
            'deletar': 'deletar',
            'delete': 'deletar',
            'remover': 'deletar',
            'remova': 'deletar',
            'apagar': 'deletar',
            'procurar': 'procurar',
            'procure': 'procurar',
            'buscar': 'procurar',
            'busque': 'procurar',
            'encontrar': 'procurar',
            'encontre': 'procurar'
        }
    
    def ler_instrucoes(self):
        """Lê instruções do arquivo na pasta agente_mcp"""
        arquivo = os.path.join(self.base_dir, 'agente_mcp', 'instrucao_cliente.txt')
        try:
            with open(arquivo, 'r') as f:
                return f.read()
        except:
            return ""
    
    def ler_historico_json(self):
        """Lê histórico do arquivo JSON"""
        historico_file = os.path.join(self.base_dir, 'agente_mcp', 'historico.json')
        try:
            with open(historico_file, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def salvar_historico(self, mensagem_usuario, resposta_claude):
        """Adiciona ao histórico JSON"""
        historico_file = os.path.join(self.base_dir, 'agente_mcp', 'historico.json')
        
        # Ler histórico existente
        historico = self.ler_historico_json()
        
        # Adicionar nova conversa
        historico.append({
            "usuario": mensagem_usuario,
            "claude": resposta_claude
        })
        
        # Salvar de volta
        with open(historico_file, 'w') as f:
            json.dump(historico, f, indent=2, ensure_ascii=False)
    
    def enviar_mensagem(self, mensagem_usuario):
        """Envia mensagem para Claude e retorna resposta"""
        # Ler arquivos de contexto
        instrucoes = self.ler_instrucoes()
        historico_json = self.ler_historico_json()
        
        # Converter histórico JSON para texto
        historico = ""
        for conversa in historico_json:
            historico += f"Usuário: {conversa['usuario']}\n"
            historico += f"Claude: {conversa['claude']}\n"
            historico += "-" * 40 + "\n"
        
        # Montar contexto completo
        contexto_completo = ""
        
        if instrucoes:
            contexto_completo += f"INSTRUÇÕES:\n{instrucoes}\n\n"
        
        if historico:
            contexto_completo += f"HISTÓRICO DA CONVERSA:\n{historico}\n\n"
        
        contexto_completo += f"MENSAGEM ATUAL:\n{mensagem_usuario}"
        
        # Montar requisição
        data = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": contexto_completo
                }
            ]
        }
        
        # Enviar para API
        try:
            response = requests.post(self.url, headers=self.headers, json=data)
            response.raise_for_status()
            
            # Extrair resposta
            resposta = response.json()
            texto_resposta = resposta['content'][0]['text']
            
            # Salvar no histórico
            self.salvar_historico(mensagem_usuario, texto_resposta)
            
            return texto_resposta
            
        except requests.exceptions.RequestException as e:
            return f"Erro na API: {e}"
        except KeyError:
            return "Erro ao processar resposta da API"
        except Exception as e:
            return f"Erro inesperado: {e}"
    
    def get_cliente_mcp(self):
        """Cria cliente MCP sob demanda"""
        if self.cliente_mcp is None:
            self.cliente_mcp = ClienteMCP()
        return self.cliente_mcp
    
    def extrair_marcadores(self, texto):
        """Extrai conteúdo dos marcadores <usuario> e <mcp>"""
        resultado = {'usuario': None, 'mcp': None}
        
        # Buscar conteúdo de <usuario>
        match_usuario = re.search(r'<usuario>(.*?)</usuario>', texto, re.DOTALL)
        if match_usuario:
            resultado['usuario'] = match_usuario.group(1).strip()
        
        # Buscar conteúdo de <mcp>
        match_mcp = re.search(r'<mcp>(.*?)</mcp>', texto, re.DOTALL)
        if match_mcp:
            resultado['mcp'] = match_mcp.group(1).strip()
        
        return resultado
    
    def processar_comando_mcp(self, comando_texto):
        """Interpreta comando em linguagem natural e executa via ClienteMCP"""
        cliente = self.get_cliente_mcp()
        
        # Limpar e preparar comando
        comando = comando_texto.lower().strip()
        palavras = comando.split()
        
        if not palavras:
            return "Erro: Comando vazio"
        
        # Identificar ação
        acao_palavra = palavras[0]
        acao = self.mapeamento_comandos.get(acao_palavra)
        
        if not acao:
            return f"Erro: Comando '{acao_palavra}' não reconhecido"
        
        try:
            # Executar comando baseado na ação
            if acao == 'ler':
                if len(palavras) < 2:
                    return "Erro: Especifique o arquivo para ler"
                arquivo = ' '.join(palavras[1:])
                return cliente.ler(arquivo)
            
            elif acao == 'escrever':
                if len(palavras) < 3:
                    return "Erro: Especifique arquivo e conteúdo"
                # Encontrar divisão entre arquivo e conteúdo
                partes = comando_texto.split(maxsplit=2)
                if len(partes) < 3:
                    return "Erro: Especifique arquivo e conteúdo"
                arquivo = partes[1]
                conteudo = partes[2]
                return cliente.escrever(arquivo, conteudo)
            
            elif acao == 'listar':
                pasta = palavras[1] if len(palavras) > 1 else "."
                return cliente.listar(pasta)
            
            elif acao == 'deletar':
                if len(palavras) < 2:
                    return "Erro: Especifique o arquivo para deletar"
                arquivo = ' '.join(palavras[1:])
                return cliente.deletar(arquivo)
            
            elif acao == 'procurar':
                if len(palavras) < 2:
                    return "Erro: Especifique o padrão de busca"
                padrao = palavras[1]
                conteudo = ' '.join(palavras[2:]) if len(palavras) > 2 else None
                return cliente.procurar(padrao, conteudo)
            
        except Exception as e:
            return f"Erro ao executar comando: {str(e)}"
    
    def limpar_resposta_mcp(self, resposta):
        """Remove estrutura JSON e mantém apenas conteúdo útil"""
        if not resposta:
            return "Comando executado com sucesso"
        
        # Se já é uma string simples, retornar
        if isinstance(resposta, str):
            # Remover prefixos comuns de erro/sucesso desnecessários
            if resposta.startswith("Erro:"):
                return resposta
            return resposta
        
        # Se for dict/json, extrair apenas valores relevantes
        if isinstance(resposta, dict):
            if 'content' in resposta:
                return str(resposta['content'])
            if 'text' in resposta:
                return str(resposta['text'])
            if 'message' in resposta:
                return str(resposta['message'])
            # Fallback: converter para string
            return json.dumps(resposta, ensure_ascii=False, indent=2)
        
        return str(resposta)
    
    def processar_com_marcadores(self, mensagem_usuario):
        """Processa mensagem com loop de marcadores MCP"""
        # Contexto acumulado de comandos MCP
        contexto_mcp = []
        
        # Enviar mensagem inicial
        resposta_claude = self.enviar_mensagem(mensagem_usuario)
        
        # Loop de processamento
        max_iteracoes = 10  # Prevenir loop infinito
        iteracao = 0
        
        while iteracao < max_iteracoes:
            iteracao += 1
            
            # Extrair marcadores
            marcadores = self.extrair_marcadores(resposta_claude)
            
            # Processar <usuario> se existir
            if marcadores['usuario']:
                print(f"\nClaude: {marcadores['usuario']}")
                # Salvar no histórico apenas o conteúdo do usuário
                self.salvar_historico(mensagem_usuario, marcadores['usuario'])
            
            # Processar <mcp> se existir
            if marcadores['mcp']:
                # Executar comando MCP
                resultado_bruto = self.processar_comando_mcp(marcadores['mcp'])
                
                # Limpar resposta
                resultado_limpo = self.limpar_resposta_mcp(resultado_bruto)
                
                # Preparar contexto para reenvio
                contexto_mcp.append(f"Comando executado: {marcadores['mcp']}")
                contexto_mcp.append(f"Resultado: {resultado_limpo}")
                
                # Reenviar para IA com resultado
                mensagem_resposta = f"Resultado do comando MCP:\n{resultado_limpo}"
                
                # Adicionar contexto anterior se houver
                if len(contexto_mcp) > 2:  # Mais de um comando executado
                    mensagem_resposta = "Contexto anterior:\n" + "\n".join(contexto_mcp[-4:-2]) + "\n\n" + mensagem_resposta
                
                # Enviar para IA (sem salvar no histórico)
                resposta_claude = self.enviar_mensagem_sem_historico(mensagem_resposta)
                
                # Continuar loop para processar nova resposta
                continue
            
            # Se não há marcadores para processar, sair do loop
            break
        
        # Fechar cliente MCP se foi criado
        if self.cliente_mcp:
            try:
                self.cliente_mcp.fechar()
                self.cliente_mcp = None
            except:
                pass
        
        return resposta_claude
    
    def enviar_mensagem_sem_historico(self, mensagem):
        """Envia mensagem para Claude sem salvar no histórico"""
        # Ler contexto mas não salvar esta interação
        instrucoes = self.ler_instrucoes()
        historico_json = self.ler_historico_json()
        
        # Converter histórico JSON para texto
        historico = ""
        for conversa in historico_json:
            historico += f"Usuário: {conversa['usuario']}\n"
            historico += f"Claude: {conversa['claude']}\n"
            historico += "-" * 40 + "\n"
        
        # Montar contexto completo
        contexto_completo = ""
        
        if instrucoes:
            contexto_completo += f"INSTRUÇÕES:\n{instrucoes}\n\n"
        
        if historico:
            contexto_completo += f"HISTÓRICO DA CONVERSA:\n{historico}\n\n"
        
        contexto_completo += f"MENSAGEM ATUAL:\n{mensagem}"
        
        # Montar requisição
        data = {
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": contexto_completo
                }
            ]
        }
        
        # Enviar para API
        try:
            response = requests.post(self.url, headers=self.headers, json=data)
            response.raise_for_status()
            
            # Extrair resposta
            resposta = response.json()
            texto_resposta = resposta['content'][0]['text']
            
            # NÃO salvar no histórico
            return texto_resposta
            
        except requests.exceptions.RequestException as e:
            return f"Erro na API: {e}"
        except KeyError:
            return "Erro ao processar resposta da API"
        except Exception as e:
            return f"Erro inesperado: {e}"


# === MODO INTERATIVO ===
if __name__ == "__main__":
    print("Chat com Claude Sonnet")
    print("Digite 'sair' para encerrar")
    print("-" * 40)
    
    # Criar chat
    chat = ChatClaude()
    
    # Loop de conversa
    while True:
        # Pegar mensagem do usuário
        mensagem = input("\nVocê: ").strip()
        
        if mensagem.lower() == 'sair':
            print("\nConversa encerrada.")
            break
        
        if not mensagem:
            continue
        
        # Processar com suporte a marcadores
        chat.processar_com_marcadores(mensagem)