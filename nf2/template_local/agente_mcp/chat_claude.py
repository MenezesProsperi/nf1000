#!/usr/bin/env python3
"""
Chat minimalista com Claude Sonnet
"""
import requests
import json
import os
import sys
import re
import time
import threading
from pathlib import Path
from datetime import datetime
from gerenciador_sessoes import GerenciadorSessoes
from config_loader import get_config
from gerenciador_api_keys import GerenciadorAPIKeys

class ChatClaude:
    def __init__(self):
        """Inicializa o chat com Claude"""
        # Carregar configurações
        self.config = get_config()
        
        # Diretório base
        self.base_dir = self.config.get_diretorio_base()
        
        # Inicializar gerenciador de chaves API
        api_file = os.path.join(self.base_dir, 'api_claude.txt')
        try:
            self.gerenciador_keys = GerenciadorAPIKeys(api_file)
        except Exception as e:
            print(f"ERRO ao inicializar gerenciador de chaves: {e}")
            print("Verifique o arquivo api_claude.txt")
            sys.exit(1)
        
        # URL da API
        self.url = "https://api.anthropic.com/v1/messages"
        
        # Configuração base para headers (sem a API key)
        self.api_version = self.config.get_api_version()
        
        # Cliente MCP (lazy loading)
        self.cliente_mcp = None
        
        # Sistema de sessões (criar primeiro)
        self.sessao = GerenciadorSessoes(self.base_dir)
        self.sessao_id = self.sessao.codigo_sessao  # Compatibilidade
        
        # Sistema de logging (criado pelo gerenciador)
        self.logger = self.sessao.criar_logger()
        
        # Sistema de contexto MCP
        self.arquivo_contexto = Path(self.sessao.caminho_contexto)
        self.lock_contexto = threading.RLock()
        self.max_size_contexto = None  # Desabilitado - sem limite de tamanho
        
        
        # Mapeamento de comandos (construir a partir de tools.json)
        self.mapeamento_comandos = self._construir_mapeamento_comandos()
    
    def _construir_mapeamento_comandos(self):
        """Constrói mapeamento de comandos a partir de tools.json"""
        mapeamento = {}
        
        # Para cada tool, mapeia os aliases para métodos locais
        tools = self.config.tools
        
        # Mapeamento de tool_name para método local (compatibilidade)
        metodos_locais = {
            'read_file': 'ler',
            'write_file': 'escrever',
            'list_files': 'listar',
            'delete_file': 'deletar',
            'search_files': 'procurar'
        }
        
        for tool_name, tool_info in tools.items():
            metodo_local = metodos_locais.get(tool_name, tool_name)
            
            # Mapear cada alias para o método local
            if 'aliases' in tool_info:
                for alias in tool_info['aliases']:
                    mapeamento[alias] = metodo_local
            
            # Mapear também o nome real
            mapeamento[tool_name] = metodo_local
        
        return mapeamento
    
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
        historico_file = self.sessao.caminho_historico
        try:
            with open(historico_file, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def salvar_historico(self, mensagem_usuario, resposta_claude):
        """Adiciona ao histórico JSON"""
        historico_file = self.sessao.caminho_historico
        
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
            "model": self.config.get_modelo_ia(),
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": contexto_completo
                }
            ]
        }
        
        # Salvar prompt enviado para IA
        try:
            painel_file = os.path.join(self.base_dir, 'painel_IA.txt')
            with open(painel_file, 'a', encoding='utf-8') as f:
                f.write("\n" + "="*80 + "\n")
                f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] PROMPT ENVIADO:\n")
                f.write(json.dumps(data, indent=2, ensure_ascii=False))
                f.write("\n")
        except:
            pass  # Não interromper fluxo se houver erro ao salvar
        
        # Log de envio
        self.logger.log_enviando_ia(json.dumps(data, ensure_ascii=False))
        
        # Enviar para API
        try:
            # Obter próxima chave do rodízio e armazenar para possível marcação de erro
            chave_atual = self.gerenciador_keys.obter_proxima_chave()
            headers = {
                "x-api-key": chave_atual,
                "anthropic-version": self.api_version,
                "content-type": "application/json"
            }
            response = requests.post(self.url, headers=headers, json=data)
            response.raise_for_status()

            # Extrair resposta
            resposta = response.json()
            texto_resposta = resposta['content'][0]['text']

            # Log de resposta recebida
            self.logger.log_resposta_ia(texto_resposta)

            # Salvar resposta da IA
            try:
                with open(painel_file, 'a', encoding='utf-8') as f:
                    f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] RESPOSTA DA IA:\n")
                    f.write(json.dumps(resposta, indent=2, ensure_ascii=False))
                    f.write("\n" + "="*80 + "\n")
            except:
                pass  # Não interromper fluxo se houver erro ao salvar

            # NÃO salvar aqui - será salvo em processar_com_marcadores
            # self.salvar_historico(mensagem_usuario, texto_resposta)

            return texto_resposta

        except requests.exceptions.HTTPError as e:
            # Verificar se é erro de rate limit ou autenticação
            if e.response and e.response.status_code in [401, 403]:
                self.logger.log_erro_api(f"Erro de autenticação com chave: {e}")
                self.gerenciador_keys.marcar_chave_com_erro(chave_atual)
            elif e.response and e.response.status_code == 429:
                self.logger.log_erro_api(f"Rate limit atingido: {e}")
                self.gerenciador_keys.marcar_chave_com_erro(chave_atual)
            else:
                self.logger.log_erro_api(f"Erro HTTP: {e}")
            return f"Erro na API: {e}"
        except requests.exceptions.RequestException as e:
            self.logger.log_erro_api(str(e))
            return f"Erro na API: {e}"
        except KeyError:
            self.logger.log_erro('PARSE', 'Erro ao processar resposta da API')
            return "Erro ao processar resposta da API"
        except Exception as e:
            self.logger.log_erro('INESPERADO', str(e))
            return f"Erro inesperado: {e}"
    
    def get_cliente_mcp(self):
        """Cria cliente MCP sob demanda"""
        if self.cliente_mcp is None:
            # Criar cliente via gerenciador de sessões
            self.cliente_mcp = self.sessao.criar_cliente_mcp_com_log(self.logger)
        return self.cliente_mcp
    
    
    def gerenciar_arquivo_contexto(self, operacao, conteudo=None, tipo='info'):
        """Gerencia operações no arquivo de contexto com segurança"""
        with self.lock_contexto:
            try:
                if operacao == 'adicionar':
                    # Formatar entrada
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    entrada = f"\n[{timestamp}] {tipo.upper()}: {conteudo}\n"
                    entrada += "-" * 50
                    
                    # Adicionar ao arquivo
                    with open(self.arquivo_contexto, 'a', encoding='utf-8') as f:
                        f.write(entrada)
                        f.flush()
                    
                elif operacao == 'ler':
                    if self.arquivo_contexto.exists():
                        return self.arquivo_contexto.read_text(encoding='utf-8')
                    return ""
                
                elif operacao == 'limpar':
                    if self.arquivo_contexto.exists():
                        self.arquivo_contexto.unlink()
                    
            except Exception as e:
                print(f"Erro ao gerenciar contexto: {e}")
                return "" if operacao == 'ler' else None
    
    
    def extrair_marcadores(self, texto):
        """Extrai conteúdo dos marcadores <usuario>, <mcp> e <contexto-mcp>"""
        resultado = {'usuario': [], 'mcp': [], 'contexto_mcp': []}
        
        # Buscar TODAS as ocorrências de <usuario>
        matches_usuario = re.findall(r'<usuario>(.*?)</usuario>', texto, re.DOTALL)
        resultado['usuario'] = [u.strip() for u in matches_usuario]
        
        # Buscar TODAS as ocorrências de <mcp> (suporta </mcp> ou </>)
        matches_mcp = re.findall(r'<mcp>(.*?)</(?:mcp|)>', texto, re.DOTALL)
        resultado['mcp'] = [m.strip() for m in matches_mcp]
        
        # Buscar TODAS as ocorrências de <contexto-mcp>
        matches_contexto = re.findall(r'<contexto-mcp>(.*?)</contexto-mcp>', texto, re.DOTALL)
        resultado['contexto_mcp'] = [c.strip() for c in matches_contexto]
        
        return resultado
    
    def processar_comando_mcp(self, comando_texto):
        """Interpreta comando em linguagem natural e executa via ClienteMCP"""
        cliente = self.get_cliente_mcp()
        
        # Limpar e preparar comando
        comando = comando_texto.strip()
        palavras = comando.split()
        
        if not palavras:
            return "Erro: Comando vazio"
        
        # Identificar ação (primeira palavra)
        acao_palavra = palavras[0]
        
        # Verificar se é uma ferramenta conhecida (nome real ou alias)
        nome_tool = self.config.get_tool_name(acao_palavra)
        
        if not nome_tool:
            return f"Erro: Comando '{acao_palavra}' não reconhecido"
        
        try:
            # Processar argumentos de forma genérica
            # Para ferramentas com estrutura simples (path, content, pattern, etc)
            argumentos = {}
            
            # Padrões comuns de argumentos baseados no nome da tool
            if nome_tool == 'read_file':
                if len(palavras) < 2:
                    return "Erro: Especifique o arquivo"
                argumentos['path'] = ' '.join(palavras[1:])
            
            elif nome_tool == 'write_file':
                if len(palavras) < 3:
                    return "Erro: Especifique arquivo e conteúdo"
                partes = comando.split(maxsplit=2)
                argumentos['path'] = partes[1]
                argumentos['content'] = partes[2] if len(partes) > 2 else ""
            
            elif nome_tool == 'list_files':
                argumentos['path'] = palavras[1] if len(palavras) > 1 else "."
            
            elif nome_tool == 'delete_file':
                if len(palavras) < 2:
                    return "Erro: Especifique o arquivo"
                argumentos['path'] = ' '.join(palavras[1:])
            
            elif nome_tool == 'search_files':
                if len(palavras) < 2:
                    return "Erro: Especifique o padrão"
                argumentos['pattern'] = palavras[1]
                if len(palavras) > 2:
                    argumentos['content'] = ' '.join(palavras[2:])
                argumentos['path'] = "."
            
            else:
                # Para outras ferramentas, passa os argumentos como estão
                # Assumindo formato: tool_name arg1 arg2 arg3...
                if len(palavras) > 1:
                    # Tenta interpretar como pares chave=valor ou argumentos posicionais
                    for i, arg in enumerate(palavras[1:]):
                        if '=' in arg:
                            chave, valor = arg.split('=', 1)
                            argumentos[chave] = valor
                        else:
                            argumentos[f'arg{i+1}'] = arg
            
            # Executar usando método genérico
            return cliente.executar_tool(nome_tool, **argumentos)
            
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
    
    def formatar_resultados_multiplos(self, resultados):
        """Formata múltiplos resultados de comandos MCP"""
        if len(resultados) == 1:
            # Manter formato atual para comando único
            return f"Resultado do comando MCP:\n{resultados[0]['resultado']}"
        
        # Formato para múltiplos comandos
        texto = "Resultados dos comandos MCP:\n\n"
        for i, item in enumerate(resultados, 1):
            texto += f"Comando {i}: {item['comando']}\n"
            texto += f"Resultado: {item['resultado']}\n"
            texto += "-" * 40 + "\n"
        
        return texto
    
    def processar_com_marcadores(self, mensagem_usuario):
        """Processa mensagem com loop de marcadores MCP e contexto persistente"""
        # Log de nova conversa
        self.logger.log_nova_conversa()
        self.logger.log_usuario_entrada(mensagem_usuario)
        
              
        # Enviar mensagem inicial
        resposta_claude = self.enviar_mensagem(mensagem_usuario)
        
        # Controle de tempo e iterações
        max_iteracoes = self.config.get_max_iteracoes()
        timeout_total = self.config.get_timeout()
        inicio = time.time()
        iteracao = 0
        
        try:
            while iteracao < max_iteracoes:
                iteracao += 1
                
                # Log de iteração
                tempo_decorrido = time.time() - inicio
                self.logger.log_iteracao(iteracao, tempo_decorrido)
                
                # Verificar timeout
                if tempo_decorrido > timeout_total:
                    self.logger.log_timeout(tempo_decorrido, iteracao)
                    self.gerenciar_arquivo_contexto(
                        'adicionar',
                        f"Timeout após {tempo_decorrido:.1f}s na iteração {iteracao}",
                        'erro'
                    )
                    print(f"\n⚠️ Timeout: Operação excedeu {timeout_total}s")
                    break
                
                # Extrair marcadores
                marcadores = self.extrair_marcadores(resposta_claude)
                self.logger.log_marcadores_detectados(marcadores)
                
                # Processar <contexto-mcp> primeiro (se existir)
                if marcadores['contexto_mcp']:
                    for contexto in marcadores['contexto_mcp']:
                        self.logger.log_contexto_mcp(contexto)
                        self.gerenciar_arquivo_contexto(
                            'adicionar',
                            contexto,
                            'explicacao'
                        )
                
                # IMPORTANTE: Se tem <mcp>, NÃO processa <usuario> agora
                # Isso evita salvar respostas inventadas quando a IA ainda vai executar comandos
                if marcadores['mcp']:
                    # Log informativo sobre pular <usuario>
                    if marcadores['usuario']:
                        self.logger.log_info("Ignorando <usuario> pois há comandos <mcp> para processar primeiro")
                
                # Processar <usuario> APENAS se NÃO houver <mcp>
                elif marcadores['usuario']:
                    for texto_usuario in marcadores['usuario']:
                        self.logger.log_usuario_saida(texto_usuario)
                        print(f"\nClaude: {texto_usuario}")
                        self.salvar_historico(mensagem_usuario, texto_usuario)
                
                # Processar <mcp> se existir
                if marcadores['mcp']:
                    try:
                        # PROCESSAR TODOS OS COMANDOS EM SEQUÊNCIA
                        todos_resultados = []
                        
                        for comando_mcp in marcadores['mcp']:
                            # Log de comando MCP
                            self.logger.log_comando_mcp(comando_mcp)
                            
                            # Registrar comando
                            self.gerenciar_arquivo_contexto(
                                'adicionar',
                                f"Executando: {comando_mcp}",
                                'comando'
                            )
                            
                            # Executar comando MCP
                            resultado_bruto = self.processar_comando_mcp(comando_mcp)
                            
                            # Limpar resposta
                            resultado_limpo = self.limpar_resposta_mcp(resultado_bruto)
                            
                            # Registrar resultado
                            self.gerenciar_arquivo_contexto(
                                'adicionar',
                                resultado_limpo[:500],  # Limitar tamanho do resultado
                                'resultado'
                            )
                            
                            # Acumular resultado
                            todos_resultados.append({
                                'comando': comando_mcp,
                                'resultado': resultado_limpo
                            })
                        
                        # ENVIAR TODOS OS RESULTADOS DE UMA VEZ
                        mensagem_resposta = self.formatar_resultados_multiplos(todos_resultados)
                        contexto_completo = self.gerenciar_arquivo_contexto('ler')
                        
                        # Log de envio de resultados para IA
                        self.logger.log_resultado_para_ia(mensagem_resposta)
                        
                        # Preparar mensagem para IA
                        mensagem_final = f"""{mensagem_resposta}

Contexto acumulado:
{contexto_completo}"""
                        
                        # Enviar para IA (sem salvar no histórico)
                        resposta_claude = self.enviar_mensagem_sem_historico(mensagem_final)
                        
                        # Continuar loop para processar nova resposta
                        continue
                        
                    except Exception as e:
                        # Log de erro MCP
                        erro_msg = f"Erro ao executar comandos MCP: {str(e)}"
                        self.logger.log_erro_mcp(str(e))
                        
                        # Registrar erro
                        self.gerenciar_arquivo_contexto(
                            'adicionar',
                            erro_msg,
                            'erro'
                        )
                        
                        # Informar IA sobre o erro
                        contexto_completo = self.gerenciar_arquivo_contexto('ler')
                        
                        mensagem_erro = f"""Erro ao executar comando:
{erro_msg}

Contexto acumulado:
{contexto_completo}"""
                        
                        resposta_claude = self.enviar_mensagem_sem_historico(mensagem_erro)
                        continue
                
                # Se não há marcadores MCP para processar, sair do loop
                if not marcadores['mcp']:
                    break
            
            # Aviso se atingiu limite de iterações
            if iteracao >= max_iteracoes:
                self.logger.log_limite_iteracoes(max_iteracoes)
                print(f"\n⚠️ Atingido limite de {max_iteracoes} iterações")
                self.gerenciar_arquivo_contexto(
                    'adicionar',
                    f"Limite de {max_iteracoes} iterações atingido",
                    'aviso'
                )
            
        finally:
            # Log de fim de conversa
            self.logger.log_fim_conversa(iteracao)
            
            # Mostrar onde o log foi salvo
            print(f"\n📊 Log detalhado salvo em: logs/{Path(self.logger.obter_caminho_log()).name}")
            
            # Cleanup garantido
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
            "model": self.config.get_modelo_ia(),
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": contexto_completo
                }
            ]
        }
        
        # Salvar prompt enviado para IA (sem histórico)
        try:
            painel_file = os.path.join(self.base_dir, 'painel_IA.txt')
            with open(painel_file, 'a', encoding='utf-8') as f:
                f.write("\n" + "="*80 + "\n")
                f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] PROMPT ENVIADO (SEM HISTÓRICO):\n")
                f.write(json.dumps(data, indent=2, ensure_ascii=False))
                f.write("\n")
        except:
            pass  # Não interromper fluxo se houver erro ao salvar
        
        # Log de envio
        self.logger.log_enviando_ia(json.dumps(data, ensure_ascii=False))
        
        # Enviar para API
        try:
            # Obter próxima chave do rodízio
            headers = {
                "x-api-key": self.gerenciador_keys.obter_proxima_chave(),
                "anthropic-version": self.api_version,
                "content-type": "application/json"
            }
            response = requests.post(self.url, headers=headers, json=data)
            response.raise_for_status()
            
            # Extrair resposta
            resposta = response.json()
            texto_resposta = resposta['content'][0]['text']
            
            # Log de resposta recebida
            self.logger.log_resposta_ia(texto_resposta)
            
            # Salvar resposta da IA
            try:
                with open(painel_file, 'a', encoding='utf-8') as f:
                    f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] RESPOSTA DA IA (SEM HISTÓRICO):\n")
                    f.write(json.dumps(resposta, indent=2, ensure_ascii=False))
                    f.write("\n" + "="*80 + "\n")
            except:
                pass  # Não interromper fluxo se houver erro ao salvar
            
            # NÃO salvar no histórico
            return texto_resposta
            
        except requests.exceptions.RequestException as e:
            self.logger.log_erro_api(str(e))
            return f"Erro na API: {e}"
        except KeyError:
            self.logger.log_erro('PARSE', 'Erro ao processar resposta da API')
            return "Erro ao processar resposta da API"
        except Exception as e:
            self.logger.log_erro('INESPERADO', str(e))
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