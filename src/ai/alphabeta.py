
from time import perf_counter

from src.game.board import Tabuleiro
from src.ai.evaluation import avaliar_tabuleiro


def _alphabeta(
    tabuleiro,
    profundidade,
    jogador_atual,
    jogador_inicial,
    alfa,
    beta,
    nos,
    cortes
):
    nos[0] += 1

    adversario = (
        Tabuleiro.JOGADOR_O
        if jogador_inicial == Tabuleiro.JOGADOR_X
        else Tabuleiro.JOGADOR_X
    )

    vencedor = tabuleiro.vencedor()

    if vencedor == jogador_inicial:
        return 1000000 + profundidade

    if vencedor == adversario:
        return -1000000 - profundidade

    if tabuleiro.empate():
        return 0

    if profundidade == 0:
        return avaliar_tabuleiro(tabuleiro, jogador_inicial)

    movimentos = tabuleiro.movimentos_legais()

    if not movimentos:
        return 0

    if jogador_atual == jogador_inicial:
        melhor_pontuacao = float("-inf")

        for coluna in movimentos:
            novo_tabuleiro = tabuleiro.copiar()
            novo_tabuleiro.jogar(coluna, jogador_atual)

            pontuacao = _alphabeta(
                novo_tabuleiro,
                profundidade - 1,
                adversario,
                jogador_inicial,
                alfa,
                beta,
                nos,
                cortes
            )

            melhor_pontuacao = max(melhor_pontuacao, pontuacao)
            alfa = max(alfa, melhor_pontuacao)

            
            if alfa >= beta:
                cortes[0] += 1
                break

        return melhor_pontuacao

    else:
        melhor_pontuacao = float("inf")

        for coluna in movimentos:
            novo_tabuleiro = tabuleiro.copiar()
            novo_tabuleiro.jogar(coluna, jogador_atual)

            pontuacao = _alphabeta(
                novo_tabuleiro,
                profundidade - 1,
                jogador_inicial,
                jogador_inicial,
                alfa,
                beta,
                nos,
                cortes
            )

            melhor_pontuacao = min(melhor_pontuacao, pontuacao)
            beta = min(beta, melhor_pontuacao)

            if alfa >= beta:
                cortes[0] += 1
                break

        return melhor_pontuacao


def buscar_melhor_jogada(tabuleiro, jogador, profundidade=4):
    if isinstance(profundidade, bool) or not isinstance(profundidade, int):
        raise ValueError("A profundidade deve ser um número inteiro.")

    if profundidade < 1:
        raise ValueError("A profundidade deve ser maior que zero.")

    if isinstance(jogador, bool) or jogador not in (
        Tabuleiro.JOGADOR_X,
        Tabuleiro.JOGADOR_O
    ):
        raise ValueError("Jogador inválido.")

    if tabuleiro.terminou():
        return {
            "coluna": None,
            "pontuacao": 0,
            "nos_visitados": 0,
            "cortes": 0,
            "tempo_segundos": 0.0
        }

    movimentos = tabuleiro.movimentos_legais()

    if not movimentos:
        return {
            "coluna": None,
            "pontuacao": 0,
            "nos_visitados": 0,
            "cortes": 0,
            "tempo_segundos": 0.0
        }

    melhor_coluna = None
    melhor_pontuacao = float("-inf")

    nos = [0]
    cortes = [0]

    alfa = float("-inf")
    beta = float("inf")

    adversario = (
        Tabuleiro.JOGADOR_O
        if jogador == Tabuleiro.JOGADOR_X
        else Tabuleiro.JOGADOR_X
    )

    inicio = perf_counter()

    for coluna in movimentos:
        novo_tabuleiro = tabuleiro.copiar()
        novo_tabuleiro.jogar(coluna, jogador)

        pontuacao = _alphabeta(
            novo_tabuleiro,
            profundidade - 1,
            adversario,
            jogador,
            alfa,
            beta,
            nos,
            cortes
        )

        if pontuacao > melhor_pontuacao:
            melhor_pontuacao = pontuacao
            melhor_coluna = coluna

        alfa = max(alfa, melhor_pontuacao)

    fim = perf_counter()

    return {
        "coluna": melhor_coluna,
        "pontuacao": melhor_pontuacao,
        "nos_visitados": nos[0],
        "cortes": cortes[0],
        "tempo_segundos": fim - inicio
    }
