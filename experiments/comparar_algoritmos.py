
from src.game.board import Tabuleiro
from src.ai.minimax import buscar_melhor_jogada as buscar_minimax
from src.ai.alphabeta import buscar_melhor_jogada as buscar_alphabeta


def criar_tabuleiro(movimentos):
    tabuleiro = Tabuleiro()
    jogador = Tabuleiro.JOGADOR_X

    for coluna in movimentos:
        tabuleiro.jogar(coluna, jogador)

        jogador = (
            Tabuleiro.JOGADOR_O
            if jogador == Tabuleiro.JOGADOR_X
            else Tabuleiro.JOGADOR_X
        )

    return tabuleiro, jogador


def comparar_algoritmos():
    cenarios = {
        "Tabuleiro vazio": [],
        "Partida inicial": [3, 2, 3, 4, 2, 4],
        "Partida intermediária": [
            3, 2, 4, 3, 2, 4, 1, 5,
            5, 1, 0, 6, 6, 0, 1, 5
        ]
    }

    profundidades = [3, 4]

    for nome, movimentos in cenarios.items():
        tabuleiro, jogador = criar_tabuleiro(movimentos)

        print(f"\n{'=' * 65}")
        print(f"CENÁRIO: {nome}")
        print(f"{'=' * 65}")

        for profundidade in profundidades:
            resultado_minimax = buscar_minimax(
                tabuleiro, jogador, profundidade
            )

            resultado_alphabeta = buscar_alphabeta(
                tabuleiro, jogador, profundidade
            )

            reducao = (
                1 - resultado_alphabeta["nos_visitados"]
                / resultado_minimax["nos_visitados"]
            ) * 100

            print(f"\nProfundidade: {profundidade}")

            print("\nMinimax:")
            print(f"  Melhor coluna: {resultado_minimax['coluna']}")
            print(f"  Pontuação: {resultado_minimax['pontuacao']}")
            print(f"  Nós visitados: {resultado_minimax['nos_visitados']}")
            print(f"  Tempo: {resultado_minimax['tempo_segundos']:.6f} s")

            print("\nAlfa-beta:")
            print(f"  Melhor coluna: {resultado_alphabeta['coluna']}")
            print(f"  Pontuação: {resultado_alphabeta['pontuacao']}")
            print(f"  Nós visitados: {resultado_alphabeta['nos_visitados']}")
            print(f"  Cortes: {resultado_alphabeta['cortes']}")
            print(f"  Tempo: {resultado_alphabeta['tempo_segundos']:.6f} s")

            print(f"\nRedução de nós: {reducao:.2f}%")

            print(
                "Mesma pontuação:",
                resultado_minimax["pontuacao"]
                == resultado_alphabeta["pontuacao"]
            )


if __name__ == "__main__":
    comparar_algoritmos()
