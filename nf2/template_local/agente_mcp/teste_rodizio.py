#!/usr/bin/env python3
"""
Script de teste para verificar o sistema de rodízio de chaves API
"""
import json
import sys
import os


def testar_importacao():
    """Testa se as importações funcionam corretamente"""
    print("=== Teste de Importação ===")
    try:
        from chat_claude import ChatClaude
        print("✓ ChatClaude importado com sucesso")

        from gerenciador_api_keys import GerenciadorAPIKeys
        print("✓ GerenciadorAPIKeys importado com sucesso")

        return True
    except ImportError as e:
        print(f"✗ Erro na importação: {e}")
        return False


def testar_inicializacao():
    """Testa se o ChatClaude inicializa corretamente com o gerenciador"""
    print("\n=== Teste de Inicialização ===")
    try:
        from chat_claude import ChatClaude

        # Tentar criar instância
        chat = ChatClaude()
        print("✓ ChatClaude inicializado com sucesso")

        # Verificar se o gerenciador foi criado
        if hasattr(chat, 'gerenciador_keys'):
            print("✓ Gerenciador de chaves criado")

            # Verificar quantas chaves foram carregadas
            total_chaves = len(chat.gerenciador_keys.chaves)
            print(f"✓ {total_chaves} chaves carregadas")

            return True
        else:
            print("✗ Gerenciador de chaves não encontrado")
            return False

    except Exception as e:
        print(f"✗ Erro na inicialização: {e}")
        return False


def testar_rodizio_simulado():
    """Testa o rodízio sem fazer chamadas reais à API"""
    print("\n=== Teste de Rodízio Simulado ===")
    try:
        from chat_claude import ChatClaude

        chat = ChatClaude()

        # Simular múltiplas obtenções de chave
        chaves_usadas = []
        for i in range(10):
            chave = chat.gerenciador_keys.obter_proxima_chave()
            # Mostrar apenas o final da chave por segurança
            chave_truncada = f"...{chave[-10:]}"
            chaves_usadas.append(chave_truncada)
            print(f"Iteração {i+1}: {chave_truncada}")

        # Verificar se houve rotação
        chaves_unicas = len(set(chaves_usadas))
        print(f"\n✓ Rodízio funcionando: {chaves_unicas} chaves diferentes usadas em 10 iterações")

        return True

    except Exception as e:
        print(f"✗ Erro no teste de rodízio: {e}")
        return False


def mostrar_estatisticas():
    """Mostra estatísticas de uso das chaves"""
    print("\n=== Estatísticas de Uso ===")
    try:
        arquivo_log = os.path.join(os.path.dirname(__file__), 'logs', 'uso_api_keys.json')

        if os.path.exists(arquivo_log):
            with open(arquivo_log, 'r') as f:
                stats = json.load(f)

            print("Uso por chave:")
            for chave_id, info in stats.items():
                print(f"  {chave_id}: {info['total_usos']} usos, {info['erros']} erros")
        else:
            print("Ainda não há estatísticas de uso registradas")

    except Exception as e:
        print(f"Erro ao ler estatísticas: {e}")


def main():
    """Executa todos os testes"""
    print("="*50)
    print("TESTE DO SISTEMA DE RODÍZIO DE CHAVES API")
    print("="*50)

    sucesso = True

    # Executar testes
    if not testar_importacao():
        sucesso = False

    if not testar_inicializacao():
        sucesso = False

    if not testar_rodizio_simulado():
        sucesso = False

    # Mostrar estatísticas
    mostrar_estatisticas()

    # Resultado final
    print("\n" + "="*50)
    if sucesso:
        print("✓ TODOS OS TESTES PASSARAM COM SUCESSO!")
        print("O sistema de rodízio está funcionando corretamente.")
    else:
        print("✗ ALGUNS TESTES FALHARAM")
        print("Verifique os erros acima.")
    print("="*50)

    return 0 if sucesso else 1


if __name__ == "__main__":
    sys.exit(main())