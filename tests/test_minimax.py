
import pytest

from src.game.board import Tabuleiro
from src.ai.minimax import buscar_melhor_jogada


def test_minimax_encontra_vitoria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 0, 0, 0, 0]
    ])

    resultado = buscar_melhor_jogada(
        tabuleiro,
        Tabuleiro.JOGADOR_X,
        profundidade=1
    )

    assert resultado["coluna"] == 3
    assert resultado["pontuacao"] > 0


def test_minimax_bloqueia_vitoria_adversaria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [-1, -1, -1, 0, 0, 0, 0]
    ])

    resultado = buscar_melhor_jogada(
        tabuleiro,
        Tabuleiro.JOGADOR_X,
        profundidade=2
    )

    assert resultado["coluna"] == 3


def test_minimax_nao_altera_tabuleiro_original():
    tabuleiro = Tabuleiro()
    tabuleiro.jogar(3, Tabuleiro.JOGADOR_X)

    copia_original = tabuleiro.copiar()

    buscar_melhor_jogada(
        tabuleiro,
        Tabuleiro.JOGADOR_O,
        profundidade=2
    )

    assert tabuleiro.tabuleiro == copia_original.tabuleiro


def test_minimax_retorna_metricas():
    tabuleiro = Tabuleiro()

    resultado = buscar_melhor_jogada(
        tabuleiro,
        Tabuleiro.JOGADOR_X,
        profundidade=2
    )

    assert resultado["coluna"] in range(7)
    assert isinstance(resultado["pontuacao"], (int, float))
    assert resultado["nos_visitados"] > 0
    assert resultado["tempo_segundos"] >= 0


def test_minimax_rejeita_profundidade_invalida():
    tabuleiro = Tabuleiro()

    with pytest.raises(ValueError):
        buscar_melhor_jogada(tabuleiro, Tabuleiro.JOGADOR_X, 0)


def test_minimax_rejeita_jogador_invalido():
    tabuleiro = Tabuleiro()

    with pytest.raises(ValueError):
        buscar_melhor_jogada(tabuleiro, 2, 2)


def test_minimax_nao_joga_em_partida_encerrada():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 1, 0, 0, 0]
    ])

    resultado = buscar_melhor_jogada(
        tabuleiro,
        Tabuleiro.JOGADOR_O,
        profundidade=2
    )

    assert resultado["coluna"] is None
    assert resultado["nos_visitados"] == 0
