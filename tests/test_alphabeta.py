
import pytest

from src.game.board import Tabuleiro
from src.ai.minimax import buscar_melhor_jogada as buscar_minimax
from src.ai.alphabeta import buscar_melhor_jogada as buscar_alphabeta


def test_alphabeta_encontra_vitoria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 0, 0, 0, 0]
    ])

    resultado = buscar_alphabeta(
        tabuleiro, Tabuleiro.JOGADOR_X, profundidade=1
    )

    assert resultado["coluna"] == 3
    assert resultado["pontuacao"] > 0


def test_alphabeta_bloqueia_vitoria_adversaria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [-1, -1, -1, 0, 0, 0, 0]
    ])

    resultado = buscar_alphabeta(
        tabuleiro, Tabuleiro.JOGADOR_X, profundidade=2
    )

    assert resultado["coluna"] == 3


def test_alphabeta_tem_mesmo_resultado_que_minimax():
    tabuleiro = Tabuleiro()

    resultado_minimax = buscar_minimax(
        tabuleiro, Tabuleiro.JOGADOR_X, profundidade=3
    )

    resultado_alphabeta = buscar_alphabeta(
        tabuleiro, Tabuleiro.JOGADOR_X, profundidade=3
    )

    assert resultado_alphabeta["coluna"] == resultado_minimax["coluna"]
    assert resultado_alphabeta["pontuacao"] == resultado_minimax["pontuacao"]


def test_alphabeta_retorna_metricas():
    tabuleiro = Tabuleiro()

    resultado = buscar_alphabeta(
        tabuleiro, Tabuleiro.JOGADOR_X, profundidade=3
    )

    assert resultado["coluna"] in range(7)
    assert resultado["nos_visitados"] > 0
    assert resultado["cortes"] >= 0
    assert resultado["tempo_segundos"] >= 0


def test_alphabeta_nao_altera_tabuleiro_original():
    tabuleiro = Tabuleiro()
    tabuleiro.jogar(3, Tabuleiro.JOGADOR_X)

    copia_original = tabuleiro.copiar()

    buscar_alphabeta(
        tabuleiro, Tabuleiro.JOGADOR_O, profundidade=3
    )

    assert tabuleiro.tabuleiro == copia_original.tabuleiro


def test_alphabeta_rejeita_profundidade_invalida():
    tabuleiro = Tabuleiro()

    with pytest.raises(ValueError):
        buscar_alphabeta(tabuleiro, Tabuleiro.JOGADOR_X, 0)


def test_alphabeta_rejeita_jogador_invalido():
    tabuleiro = Tabuleiro()

    with pytest.raises(ValueError):
        buscar_alphabeta(tabuleiro, 2, 2)


def test_alphabeta_nao_joga_em_partida_encerrada():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 1, 0, 0, 0]
    ])

    resultado = buscar_alphabeta(
        tabuleiro, Tabuleiro.JOGADOR_O, profundidade=2
    )

    assert resultado["coluna"] is None
    assert resultado["nos_visitados"] == 0
    assert resultado["cortes"] == 0
