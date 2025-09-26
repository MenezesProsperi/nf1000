#!/usr/bin/env python3
"""
Sistema de Logging para rastreamento detalhado de todas as interações
entre Usuário, IA Claude e Servidor MCP.
"""

import os
import time
import threading
from datetime import datetime
from pathlib import Path
from config_loader import get_config


class LoggerSistema:
    def __init__(self, base_dir=None, sessao_id=None):
        """Inicializa o sistema de logging"""
        # Carregar configurações
        self.config = get_config()
        
        # Diretório base
        if base_dir is None:
            base_dir = self.config.get_diretorio_base()
        self.base_dir = base_dir
        self.sessao_id = sessao_id
        
        # Criar pasta de logs se não existir
        self.logs_dir = Path(base_dir) / 'agente_mcp' / 'logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Criar arquivo de log com timestamp e sessão
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if sessao_id:
            self.log_file = self.logs_dir / f'logs_{sessao_id}_{timestamp}.txt'
        else:
            self.log_file = self.logs_dir / f'logs_sistema_{timestamp}.txt'
        
        # Lock para thread-safety
        self.lock = threading.RLock()
        
        # Controle de tempo
        self.inicio_conversa = None
        self.inicio_operacao = None
        
        # Escrever cabeçalho inicial
        self._escrever(f"{'='*60}")
        self._escrever(f"SISTEMA DE LOGGING INICIADO")
        if self.sessao_id:
            self._escrever(f"Sessão: {self.sessao_id}")
        self._escrever(f"Data/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self._escrever(f"Arquivo: {self.log_file.name}")
        self._escrever(f"{'='*60}\n")
    
    def _escrever(self, mensagem):
        """Escreve mensagem no arquivo de log com timestamp"""
        with self.lock:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
            linha = f"[{timestamp}] {mensagem}\n"
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(linha)
                f.flush()  # Força escrita imediata para tempo real
    
    def _tempo_decorrido(self, inicio):
        """Calcula tempo decorrido desde um ponto"""
        if inicio:
            return f"{time.time() - inicio:.3f}s"
        return "N/A"
    
    # ========== LOGS DE CONVERSA ==========
    
    def log_nova_conversa(self):
        """Marca início de nova conversa"""
        self.inicio_conversa = time.time()
        self._escrever(f"{'='*30} NOVA CONVERSA {'='*30}")
    
    def log_fim_conversa(self, total_iteracoes=0):
        """Marca fim da conversa"""
        tempo_total = self._tempo_decorrido(self.inicio_conversa)
        self._escrever(f"{'='*20} FIM DA CONVERSA {'='*20}")
        self._escrever(f"  → Total de iterações: {total_iteracoes}")
        self._escrever(f"  → Tempo total: {tempo_total}")
        self._escrever("")
    
    # ========== LOGS DE USUÁRIO ==========
    
    def log_usuario_entrada(self, mensagem):
        """Log de mensagem recebida do usuário"""
        tamanho = len(mensagem)
        preview = mensagem[:50] + "..." if len(mensagem) > 50 else mensagem
        self._escrever(f"[USUARIO→SISTEMA] Mensagem recebida ({tamanho} chars)")
        self._escrever(f"  → Preview: {preview}")
    
    def log_usuario_saida(self, conteudo):
        """Log de mensagem enviada para o usuário"""
        tamanho = len(conteudo)
        preview = conteudo[:50] + "..." if len(conteudo) > 50 else conteudo
        self._escrever(f"[SISTEMA→USUARIO] Exibindo mensagem ({tamanho} chars)")
        self._escrever(f"  → Preview: {preview}")
    
    # ========== LOGS DE IA ==========
    
    def log_enviando_ia(self, prompt_completo):
        """Log de envio de prompt para IA"""
        self.inicio_operacao = time.time()
        tamanho = len(prompt_completo)
        self._escrever(f"[SISTEMA→IA] Enviando prompt para API Claude ({tamanho} chars)")
    
    def log_resposta_ia(self, resposta, sem_historico=False):
        """Log de resposta recebida da IA"""
        tempo = self._tempo_decorrido(self.inicio_operacao)
        tamanho = len(resposta)
        tipo = " (SEM HISTÓRICO)" if sem_historico else ""
        self._escrever(f"[IA→SISTEMA] Resposta recebida{tipo} ({tamanho} chars) em {tempo}")
        
        # Preview da resposta
        preview = resposta[:100] + "..." if len(resposta) > 100 else resposta
        self._escrever(f"  → Preview: {preview}")
    
    # ========== LOGS DE MARCADORES ==========
    
    def log_marcadores_detectados(self, marcadores):
        """Log de marcadores detectados na resposta"""
        tipos = []
        if marcadores.get('usuario'):
            tipos.append(f"<usuario>:{len(marcadores['usuario'])}")
        if marcadores.get('mcp'):
            tipos.append(f"<mcp>:{len(marcadores['mcp'])}")
        if marcadores.get('contexto_mcp'):
            tipos.append(f"<contexto-mcp>:{len(marcadores['contexto_mcp'])}")
        
        if tipos:
            self._escrever(f"[PROCESSAMENTO] Marcadores detectados: {' '.join(tipos)}")
        else:
            self._escrever(f"[PROCESSAMENTO] Nenhum marcador detectado")
    
    def log_contexto_mcp(self, contexto):
        """Log de contexto MCP sendo adicionado"""
        tamanho = len(contexto)
        preview = contexto[:50] + "..." if len(contexto) > 50 else contexto
        self._escrever(f"[CONTEXTO-MCP] Adicionando contexto ({tamanho} chars)")
        self._escrever(f"  → Preview: {preview}")
    
    # ========== LOGS DE MCP ==========
    
    def log_comando_mcp(self, comando):
        """Log de comando MCP a ser executado"""
        self._escrever(f"[MCP] Comando a executar: \"{comando}\"")
    
    def log_mcp_para_servidor(self, comando):
        """Log de comando sendo enviado para servidor MCP"""
        self.inicio_operacao = time.time()
        self._escrever(f"[MCP→SERVIDOR] Enviando comando para servidor MCP")
        self._escrever(f"  → Comando: {comando}")
    
    def log_servidor_resposta(self, resposta):
        """Log de resposta recebida do servidor MCP"""
        tempo = self._tempo_decorrido(self.inicio_operacao)
        tamanho = len(str(resposta))
        self._escrever(f"[SERVIDOR→MCP] Resposta recebida ({tamanho} chars) em {tempo}")
        
        # Preview da resposta
        resposta_str = str(resposta)
        preview = resposta_str[:100] + "..." if len(resposta_str) > 100 else resposta_str
        self._escrever(f"  → Preview: {preview}")
    
    def log_resultado_para_ia(self, mensagem_resposta):
        """Log de resultados MCP sendo enviados para IA"""
        tamanho = len(mensagem_resposta)
        self._escrever(f"[SISTEMA→IA] Enviando resultados MCP ({tamanho} chars)")
    
    # ========== LOGS DE CONTROLE ==========
    
    def log_iteracao(self, numero, tempo_decorrido):
        """Log de iteração do loop principal"""
        self._escrever(f"[LOOP] Iteração {numero} - Tempo decorrido: {tempo_decorrido:.1f}s")
    
    def log_timeout(self, tempo_decorrido, iteracao):
        """Log de timeout"""
        self._escrever(f"[ERRO] TIMEOUT após {tempo_decorrido:.1f}s na iteração {iteracao}")
    
    def log_limite_iteracoes(self, max_iteracoes):
        """Log de limite de iterações atingido"""
        self._escrever(f"[AVISO] Limite de {max_iteracoes} iterações atingido")
    
    # ========== LOGS DE ERRO ==========
    
    def log_erro(self, tipo, mensagem):
        """Log genérico de erro"""
        self._escrever(f"[ERRO-{tipo.upper()}] {mensagem}")
    
    def log_erro_api(self, erro):
        """Log de erro na API"""
        self._escrever(f"[ERRO-API] Erro na comunicação com API Claude: {erro}")
    
    def log_erro_mcp(self, erro):
        """Log de erro no MCP"""
        self._escrever(f"[ERRO-MCP] Erro ao executar comando MCP: {erro}")
    
    # ========== UTILITÁRIOS ==========
    
    def log_info(self, mensagem):
        """Log de informação genérica"""
        self._escrever(f"[INFO] {mensagem}")
    
    def log_debug(self, mensagem):
        """Log de debug"""
        self._escrever(f"[DEBUG] {mensagem}")
    
    def obter_caminho_log(self):
        """Retorna o caminho completo do arquivo de log"""
        return str(self.log_file)


# Cliente MCP com logging integrado
class ClienteMCPComLog:
    """Wrapper para ClienteMCP com logging integrado"""
    
    def __init__(self, cliente_original, logger):
        self.cliente = cliente_original
        self.logger = logger
    
    def __getattr__(self, name):
        """Intercepta chamadas de método para adicionar logging"""
        attr = getattr(self.cliente, name)
        
        if callable(attr) and name in ['ler', 'escrever', 'listar', 'deletar', 'procurar']:
            def wrapper(*args, **kwargs):
                # Log antes da execução
                self.logger.log_mcp_para_servidor(f"{name} {args}")
                
                # Executar comando
                resultado = attr(*args, **kwargs)
                
                # Log depois da execução
                self.logger.log_servidor_resposta(resultado)
                
                return resultado
            
            return wrapper
        
        return attr
    
    def fechar(self):
        """Fecha o cliente"""
        if hasattr(self.cliente, 'fechar'):
            self.cliente.fechar()


if __name__ == "__main__":
    # Teste do logger
    logger = LoggerSistema()
    
    logger.log_nova_conversa()
    logger.log_usuario_entrada("Olá, teste do sistema")
    logger.log_enviando_ia("Prompt completo com contexto...")
    time.sleep(0.5)
    logger.log_resposta_ia("Resposta da IA com marcadores")
    logger.log_marcadores_detectados({'usuario': ['msg1'], 'mcp': ['cmd1', 'cmd2']})
    logger.log_comando_mcp("ler arquivo.txt")
    logger.log_mcp_para_servidor("ler arquivo.txt")
    time.sleep(0.3)
    logger.log_servidor_resposta("Conteúdo do arquivo")
    logger.log_usuario_saida("Mensagem para o usuário")
    logger.log_fim_conversa(2)
    
    print(f"✅ Teste concluído. Log salvo em: {logger.obter_caminho_log()}")