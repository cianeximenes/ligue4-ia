import pytest

from src.ai.alphabeta import buscar_melhor_jogada as buscar_alphabeta
from src.ai.minimax import buscar_melhor_jogada as buscar_minimax
from src.game.board import Tabuleiro


VITORIAS = {
    "horizontal": [0, 0, 1, 1, 2, 2, 3],
    "vertical": [0, 1, 0, 1, 0, 1, 0],
    "diagonal_ascendente": [0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3],
    "diagonal_descendente": [6, 5, 5, 4, 4, 3, 4, 3, 3, 0, 3],
}

EMPATE = [
    5, 4, 5, 0, 6, 2, 4, 5, 5, 0, 4, 1, 1, 0, 4, 5, 6, 5, 3, 1, 1,
    2, 2, 6, 2, 6, 6, 3, 6, 2, 0, 3, 0, 3, 3, 4, 3, 1, 4, 2, 1, 0,
]


def reproduzir(jogadas):
    tabuleiro = Tabuleiro()

    for indice, coluna in enumerate(jogadas):
        assert not tabuleiro.terminou()
        tabuleiro.jogar(coluna, 1 if indice % 2 == 0 else -1)

    return tabuleiro


@pytest.mark.parametrize("jogadas", VITORIAS.values(), ids=VITORIAS.keys())
def test_vitoria_nas_quatro_orientacoes(jogadas):
    tabuleiro = reproduzir(jogadas)

    assert tabuleiro.vencedor() == Tabuleiro.JOGADOR_X
    assert len(tabuleiro.linha_vencedora()) == 4


def test_coluna_cheia():
    tabuleiro = reproduzir([0, 0, 0, 0, 0, 0])

    assert 0 not in tabuleiro.movimentos_legais()

    with pytest.raises(ValueError):
        tabuleiro.jogar(0, Tabuleiro.JOGADOR_X)


def test_bloqueio_apos_o_fim():
    tabuleiro = reproduzir(VITORIAS["horizontal"])

    assert tabuleiro.movimentos_legais() == []

    with pytest.raises(ValueError):
        tabuleiro.jogar(6, Tabuleiro.JOGADOR_O)


def test_empate_em_sequencia_legal():
    tabuleiro = reproduzir(EMPATE)

    assert len(EMPATE) == 42
    assert tabuleiro.empate()
    assert tabuleiro.vencedor() is None


@pytest.mark.parametrize("profundidade", [2, 4, 5])
def test_minimax_e_alphabeta_equivalentes(profundidade):
    tabuleiro = reproduzir([3, 3, 2, 4, 4, 2, 1, 5])
    minimax = buscar_minimax(tabuleiro, 1, profundidade)
    alphabeta = buscar_alphabeta(tabuleiro, 1, profundidade)

    assert minimax["coluna"] == alphabeta["coluna"]
    assert minimax["pontuacao"] == alphabeta["pontuacao"]
    assert alphabeta["nos_visitados"] <= minimax["nos_visitados"]