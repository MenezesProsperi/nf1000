#!/usr/bin/env python3
"""
Gerenciador de rotação de chaves API para Claude
Implementa rodízio circular entre múltiplas chaves API
"""
import os
import threading
from typing import List, Optional
from datetime import datetime
import json


class GerenciadorAPIKeys:
    """Gerenciador de chaves API com rodízio automático"""

    def __init__(self, arquivo_chaves: str):
        """
        Inicializa o gerenciador com as chaves do arquivo

        Args:
            arquivo_chaves: Caminho para o arquivo com as chaves API
        """
        self.arquivo_chaves = arquivo_chaves
        self.chaves: List[str] = []
        self.indice_atual: int = 0
        self.lock = threading.Lock()
        self.chaves_com_erro: set = set()
        self.uso_por_chave: dict = {}
        self.arquivo_log = os.path.join(os.path.dirname(arquivo_chaves), 'logs', 'uso_api_keys.json')

        # Carregar as chaves
        self._carregar_chaves()

        # Carregar histórico de uso se existir
        self._carregar_historico_uso()

    def _carregar_chaves(self) -> None:
        """Carrega todas as chaves do arquivo"""
        try:
            with open(self.arquivo_chaves, 'r') as f:
                linhas = f.readlines()

            # Filtrar apenas linhas não vazias e que parecem ser chaves
            self.chaves = [
                linha.strip()
                for linha in linhas
                if linha.strip() and linha.strip().startswith('sk-')
            ]

            if not self.chaves:
                raise ValueError("Nenhuma chave API válida encontrada no arquivo")

            print(f"[GerenciadorAPIKeys] {len(self.chaves)} chaves carregadas com sucesso")

        except Exception as e:
            print(f"[GerenciadorAPIKeys] Erro ao carregar chaves: {e}")
            raise

    def _carregar_historico_uso(self) -> None:
        """Carrega histórico de uso das chaves se existir"""
        try:
            if os.path.exists(self.arquivo_log):
                with open(self.arquivo_log, 'r') as f:
                    self.uso_por_chave = json.load(f)
        except Exception:
            # Se falhar ao carregar, inicializa vazio
            self.uso_por_chave = {}

    def _salvar_historico_uso(self) -> None:
        """Salva histórico de uso das chaves"""
        try:
            # Criar diretório de logs se não existir
            os.makedirs(os.path.dirname(self.arquivo_log), exist_ok=True)

            with open(self.arquivo_log, 'w') as f:
                json.dump(self.uso_por_chave, f, indent=2)
        except Exception as e:
            print(f"[GerenciadorAPIKeys] Erro ao salvar histórico: {e}")

    def obter_proxima_chave(self) -> str:
        """
        Retorna a próxima chave disponível no rodízio

        Returns:
            str: A chave API a ser usada
        """
        with self.lock:
            tentativas = 0
            max_tentativas = len(self.chaves)

            while tentativas < max_tentativas:
                # Obter chave atual
                chave_atual = self.chaves[self.indice_atual]
                chave_id = f"chave_{self.indice_atual + 1}"

                # Verificar se a chave não está marcada com erro
                if chave_id not in self.chaves_com_erro:
                    # Registrar uso
                    timestamp = datetime.now().isoformat()

                    if chave_id not in self.uso_por_chave:
                        self.uso_por_chave[chave_id] = {
                            'total_usos': 0,
                            'ultimo_uso': None,
                            'erros': 0
                        }

                    self.uso_por_chave[chave_id]['total_usos'] += 1
                    self.uso_por_chave[chave_id]['ultimo_uso'] = timestamp

                    # Salvar histórico
                    self._salvar_historico_uso()

                    # Log do uso
                    print(f"[GerenciadorAPIKeys] Usando {chave_id} (índice {self.indice_atual})")

                    # Avançar para próxima chave no próximo uso
                    self.indice_atual = (self.indice_atual + 1) % len(self.chaves)

                    return chave_atual

                # Se a chave tem erro, tentar a próxima
                self.indice_atual = (self.indice_atual + 1) % len(self.chaves)
                tentativas += 1

            # Se todas as chaves têm erro, limpar erros e tentar novamente
            print("[GerenciadorAPIKeys] Todas as chaves com erro. Resetando status...")
            self.chaves_com_erro.clear()

            # Retornar a primeira chave disponível
            chave_atual = self.chaves[0]
            self.indice_atual = 1
            return chave_atual

    def marcar_chave_com_erro(self, chave: str) -> None:
        """
        Marca uma chave como tendo erro (temporariamente indisponível)

        Args:
            chave: A chave API que apresentou erro
        """
        with self.lock:
            # Encontrar o índice da chave
            try:
                indice = self.chaves.index(chave)
                chave_id = f"chave_{indice + 1}"

                # Marcar como erro
                self.chaves_com_erro.add(chave_id)

                # Atualizar estatísticas
                if chave_id in self.uso_por_chave:
                    self.uso_por_chave[chave_id]['erros'] += 1
                    self._salvar_historico_uso()

                print(f"[GerenciadorAPIKeys] {chave_id} marcada com erro")

            except ValueError:
                print(f"[GerenciadorAPIKeys] Chave não encontrada no pool")

    def limpar_erros(self) -> None:
        """Limpa todas as marcações de erro das chaves"""
        with self.lock:
            self.chaves_com_erro.clear()
            print("[GerenciadorAPIKeys] Status de erro limpo para todas as chaves")

    def obter_estatisticas(self) -> dict:
        """
        Retorna estatísticas de uso das chaves

        Returns:
            dict: Estatísticas de uso por chave
        """
        with self.lock:
            estatisticas = {
                'total_chaves': len(self.chaves),
                'chaves_ativas': len(self.chaves) - len(self.chaves_com_erro),
                'chaves_com_erro': list(self.chaves_com_erro),
                'uso_detalhado': self.uso_por_chave,
                'proxima_chave': f"chave_{self.indice_atual + 1}"
            }
            return estatisticas

    def resetar_rodizio(self) -> None:
        """Reseta o rodízio para começar da primeira chave"""
        with self.lock:
            self.indice_atual = 0
            print("[GerenciadorAPIKeys] Rodízio resetado para a primeira chave")


# Função de compatibilidade para uso direto
def criar_gerenciador(arquivo_chaves: str) -> GerenciadorAPIKeys:
    """
    Cria uma instância do gerenciador de chaves

    Args:
        arquivo_chaves: Caminho para o arquivo com as chaves

    Returns:
        GerenciadorAPIKeys: Instância configurada do gerenciador
    """
    return GerenciadorAPIKeys(arquivo_chaves)


if __name__ == "__main__":
    # Teste do gerenciador
    import sys

    # Verificar se o arquivo de chaves existe
    arquivo = os.path.join(os.path.dirname(__file__), '..', 'api_claude.txt')

    if not os.path.exists(arquivo):
        print(f"Arquivo de chaves não encontrado: {arquivo}")
        sys.exit(1)

    # Criar gerenciador
    gerenciador = GerenciadorAPIKeys(arquivo)

    # Testar rodízio
    print("\n=== Teste de Rodízio ===")
    for i in range(10):
        chave = gerenciador.obter_proxima_chave()
        print(f"Iteração {i+1}: Chave obtida (final: ...{chave[-10:]})")

    # Mostrar estatísticas
    print("\n=== Estatísticas de Uso ===")
    stats = gerenciador.obter_estatisticas()
    print(json.dumps(stats, indent=2))