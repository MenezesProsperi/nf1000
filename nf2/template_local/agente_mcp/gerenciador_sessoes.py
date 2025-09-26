#!/usr/bin/env python3
"""
Gerenciador de Sessões - Sistema de códigos de telefone para organização de conversas
"""
import os
import json
import random
from pathlib import Path
from logger_sistema import LoggerSistema, ClienteMCPComLog
from cliente_simples import ClienteMCP
from config_loader import get_config


class GerenciadorSessoes:
    def __init__(self, base_dir=None):
        """Inicializa gerenciador e cria nova sessão"""
        # Carregar configurações
        self.config = get_config()
        
        # Define diretório base
        if base_dir is None:
            base_dir = self.config.get_diretorio_base()
        self.base_dir = base_dir
        
        # Gera código da sessão
        self.codigo_sessao = self.gerar_codigo_telefone()
        
        # Cria estrutura de pastas e arquivos
        self.criar_estrutura_sessao()
    
    def gerar_codigo_telefone(self):
        """Gera código no formato de telefone brasileiro"""
        # DDD entre 11 e 99
        ddd = random.randint(11, 99)
        
        # Decide se terá 8 ou 9 dígitos (50% chance cada)
        if random.choice([True, False]):
            # 9 dígitos (celular moderno)
            numero = random.randint(900000000, 999999999)
        else:
            # 8 dígitos (telefone tradicional)
            numero = random.randint(20000000, 99999999)
        
        return f"{ddd}{numero}"
    
    def criar_estrutura_sessao(self):
        """Cria pasta da sessão e arquivo de histórico vazio"""
        # Criar pasta sessoes se não existir
        sessoes_dir = Path(self.base_dir) / 'agente_mcp' / 'sessoes'
        sessoes_dir.mkdir(parents=True, exist_ok=True)
        
        # Criar pasta da sessão
        self.pasta_sessao = sessoes_dir / self.codigo_sessao
        self.pasta_sessao.mkdir(exist_ok=True)
        
        # Criar arquivo de histórico vazio se não existir
        historico_path = self.pasta_sessao / f"{self.codigo_sessao}.json"
        if not historico_path.exists():
            with open(historico_path, 'w') as f:
                json.dump([], f)
    
    @property
    def caminho_historico(self):
        """Retorna caminho completo do arquivo de histórico"""
        return str(self.pasta_sessao / f"{self.codigo_sessao}.json")
    
    @property
    def caminho_contexto(self):
        """Retorna caminho completo do arquivo de contexto"""
        return str(self.pasta_sessao / f"{self.codigo_sessao}_contexto.txt")
    
    def criar_logger(self):
        """Cria um logger configurado para esta sessão"""
        return LoggerSistema(self.base_dir, self.codigo_sessao)
    
    def criar_cliente_mcp(self):
        """Cria um cliente MCP configurado para esta sessão"""
        return ClienteMCP(self.base_dir, self.codigo_sessao)
    
    def criar_cliente_mcp_com_log(self, logger):
        """Cria um cliente MCP com logging integrado para esta sessão"""
        cliente = self.criar_cliente_mcp()
        return ClienteMCPComLog(cliente, logger)


# Teste simples
if __name__ == "__main__":
    sessao = GerenciadorSessoes()
    print(f"Código da sessão: {sessao.codigo_sessao}")
    print(f"Histórico em: {sessao.caminho_historico}")
    print(f"Contexto em: {sessao.caminho_contexto}")