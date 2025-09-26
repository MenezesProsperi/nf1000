#!/usr/bin/env python3
"""
Módulo para carregar e gerenciar configurações do sistema
"""
import json
import os
from pathlib import Path


class ConfigLoader:
    def __init__(self, base_dir=None):
        """Inicializa o carregador de configurações"""
        if base_dir is None:
            # Detecta diretório base automaticamente
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.base_dir = base_dir
        self.config_dir = os.path.join(base_dir, 'config')
        
        # Carrega configurações
        self.config = self._load_config()
        self.tools = self._load_tools()
        
        # Cria mapeamento reverso de aliases
        self.alias_to_tool = self._build_alias_mapping()
    
    def _load_config(self):
        """Carrega arquivo config.json"""
        config_file = os.path.join(self.config_dir, 'config.json')
        
        if not os.path.exists(config_file):
            raise FileNotFoundError(f"Arquivo de configuração não encontrado: {config_file}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Valida campos obrigatórios
        required_fields = {
            'sistema': ['diretorio_base', 'node_path', 'modelo_ia', 'api_version'],
            'servidor': ['caminho_relativo']
        }
        
        for section, fields in required_fields.items():
            if section not in config:
                raise ValueError(f"Seção '{section}' não encontrada em config.json")
            for field in fields:
                if field not in config[section]:
                    raise ValueError(f"Campo '{field}' não encontrado em config.json['{section}']")
        
        # Atualiza diretorio_base se estiver usando o padrão
        if config['sistema']['diretorio_base'] == "/home/andre/Desktop/projetos/agente0":
            config['sistema']['diretorio_base'] = self.base_dir
        
        return config
    
    def _load_tools(self):
        """Carrega arquivo tools.json"""
        tools_file = os.path.join(self.config_dir, 'tools.json')
        
        if not os.path.exists(tools_file):
            raise FileNotFoundError(f"Arquivo de tools não encontrado: {tools_file}")
        
        with open(tools_file, 'r', encoding='utf-8') as f:
            tools_data = json.load(f)
        
        if 'tools' not in tools_data:
            raise ValueError("Campo 'tools' não encontrado em tools.json")
        
        return tools_data['tools']
    
    def _build_alias_mapping(self):
        """Constrói mapeamento de aliases para nomes reais de tools"""
        mapping = {}
        
        for tool_name, tool_info in self.tools.items():
            # Mapeia cada alias para o nome real da tool
            if 'aliases' in tool_info:
                for alias in tool_info['aliases']:
                    mapping[alias] = tool_name
            
            # Também mapeia o nome real para si mesmo
            mapping[tool_name] = tool_name
        
        return mapping
    
    def get_tool_name(self, alias):
        """Retorna o nome real da tool dado um alias"""
        return self.alias_to_tool.get(alias)
    
    def get_config(self, path=None):
        """
        Retorna configuração completa ou valor específico
        Exemplo: get_config('sistema.node_path')
        """
        if path is None:
            return self.config
        
        # Navega pelo caminho (ex: 'sistema.node_path')
        keys = path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        
        return value
    
    def get_diretorio_base(self):
        """Retorna o diretório base do sistema"""
        return self.config['sistema']['diretorio_base']
    
    def get_node_path(self):
        """Retorna o caminho do Node.js"""
        return self.config['sistema']['node_path']
    
    def get_servidor_path(self):
        """Retorna o caminho completo do servidor MCP"""
        return os.path.join(
            self.get_diretorio_base(),
            self.config['servidor']['caminho_relativo']
        )
    
    def get_modelo_ia(self):
        """Retorna o modelo da IA"""
        return self.config['sistema']['modelo_ia']
    
    def get_api_version(self):
        """Retorna a versão da API"""
        return self.config['sistema']['api_version']
    
    def get_timeout(self):
        """Retorna o timeout em segundos"""
        return self.config['sistema'].get('timeout_segundos', 300)
    
    def get_max_iteracoes(self):
        """Retorna o máximo de iterações"""
        return self.config['sistema'].get('max_iteracoes', 30)


# Instância global para facilitar uso
_config_instance = None

def get_config():
    """Retorna instância global do ConfigLoader"""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
    return _config_instance


# Teste básico
if __name__ == "__main__":
    config = get_config()
    
    print("=== Configurações Carregadas ===")
    print(f"Diretório Base: {config.get_diretorio_base()}")
    print(f"Node Path: {config.get_node_path()}")
    print(f"Servidor Path: {config.get_servidor_path()}")
    print(f"Modelo IA: {config.get_modelo_ia()}")
    print(f"Timeout: {config.get_timeout()}s")
    print(f"Max Iterações: {config.get_max_iteracoes()}")
    
    print("\n=== Mapeamento de Aliases ===")
    print(f"'ler' → '{config.get_tool_name('ler')}'")
    print(f"'escrever' → '{config.get_tool_name('escrever')}'")
    print(f"'listar' → '{config.get_tool_name('listar')}'")
    print(f"'read_file' → '{config.get_tool_name('read_file')}'")