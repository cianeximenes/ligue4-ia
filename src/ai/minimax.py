
from time import perf_counter

from src.game.board import Tabuleiro
from src.ai.evaluation import avaliar_tabuleiro


def _minimax(tabuleiro, profundidade, jogador_atual, jogador_inicial, nos):
    nos[0] += 1

    adversario = (
        Tabuleiro.JOGADOR_O
        if jogador_inicial == Tabuleiro.JOGADOR_X
        else Tabuleiro.JOGADOR_X
    )

    # Verifica se a partida terminou
    vencedor = tabuleiro.vencedor()

    if vencedor == jogador_inicial:
        return 1000000 + profundidade

    if vencedor == adversario:
        return -1000000 - profundidade

    if tabuleiro.empate():
        return 0

    # Quando a profundidade chega a zero, avalia o tabuleiro
    if profundidade == 0:
        return avaliar_tabuleiro(tabuleiro, jogador_inicial)

    movimentos = tabuleiro.movimentos_legais()

    if not movimentos:
        return 0

    # A IA tenta maximizar a pontuação
    if jogador_atual == jogador_inicial:
        melhor_pontuacao = float("-inf")

        for coluna in movimentos:
            novo_tabuleiro = tabuleiro.copiar()
            novo_tabuleiro.jogar(coluna, jogador_atual)

            proximo_jogador = adversario

            pontuacao = _minimax(
                novo_tabuleiro,
                profundidade - 1,
                proximo_jogador,
                jogador_inicial,
                nos
            )

            melhor_pontuacao = max(melhor_pontuacao, pontuacao)

        return melhor_pontuacao

    # O adversário tenta minimizar a pontuação da IA
    else:
        melhor_pontuacao = float("inf")

        for coluna in movimentos:
            novo_tabuleiro = tabuleiro.copiar()
            novo_tabuleiro.jogar(coluna, jogador_atual)

            proximo_jogador = jogador_inicial

            pontuacao = _minimax(
                novo_tabuleiro,
                profundidade - 1,
                proximo_jogador,
                jogador_inicial,
                nos
            )

            melhor_pontuacao = min(melhor_pontuacao, pontuacao)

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
            "tempo_segundos": 0.0
        }

    movimentos = tabuleiro.movimentos_legais()

    if not movimentos:
        return {
            "coluna": None,
            "pontuacao": 0,
            "nos_visitados": 0,
            "tempo_segundos": 0.0
        }

    melhor_coluna = None
    melhor_pontuacao = float("-inf")
    nos = [0]

    inicio = perf_counter()

    adversario = (
        Tabuleiro.JOGADOR_O
        if jogador == Tabuleiro.JOGADOR_X
        else Tabuleiro.JOGADOR_X
    )

    for coluna in movimentos:
        novo_tabuleiro = tabuleiro.copiar()
        novo_tabuleiro.jogar(coluna, jogador)

        pontuacao = _minimax(
            novo_tabuleiro,
            profundidade - 1,
            adversario,
            jogador,
            nos
        )

        if pontuacao > melhor_pontuacao:
            melhor_pontuacao = pontuacao
            melhor_coluna = coluna

    fim = perf_counter()

    return {
        "coluna": melhor_coluna,
        "pontuacao": melhor_pontuacao,
        "nos_visitados": nos[0],
        "tempo_segundos": fim - inicio
    }
