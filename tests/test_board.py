
import pytest

from src.game.board import Tabuleiro


def test_tabuleiro_inicial():
    tabuleiro = Tabuleiro()

    assert len(tabuleiro.tabuleiro) == 6
    assert len(tabuleiro.tabuleiro[0]) == 7
    assert tabuleiro.movimentos_legais() == list(range(7))
    assert not tabuleiro.terminou()


def test_peca_cai_na_ultima_linha():
    tabuleiro = Tabuleiro()

    posicao = tabuleiro.jogar(3, Tabuleiro.JOGADOR_X)

    assert posicao == (5, 3)
    assert tabuleiro.tabuleiro[5][3] == Tabuleiro.JOGADOR_X


def test_pecas_se_acumulam_na_coluna():
    tabuleiro = Tabuleiro()

    tabuleiro.jogar(3, Tabuleiro.JOGADOR_X)
    posicao = tabuleiro.jogar(3, Tabuleiro.JOGADOR_O)

    assert posicao == (4, 3)
    assert tabuleiro.tabuleiro[4][3] == Tabuleiro.JOGADOR_O


@pytest.mark.parametrize("tabuleiro_teste", [
    # Vitória horizontal
    [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 1, 0, 0, 0]
    ],

    # Vitória vertical
    [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0]
    ],

    # Vitória diagonal descendente
    [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 1, 0, 0, 0]
    ],

    # Vitória diagonal ascendente
    [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0]
    ]
])
def test_detectar_vitoria(tabuleiro_teste):
    tabuleiro = Tabuleiro(tabuleiro_teste)

    assert tabuleiro.vencedor() == Tabuleiro.JOGADOR_X
    assert tabuleiro.terminou()


def test_coluna_cheia():
    tabuleiro = Tabuleiro()

    for i in range(6):
        jogador = (
            Tabuleiro.JOGADOR_X if i % 2 == 0
            else Tabuleiro.JOGADOR_O
        )
        tabuleiro.jogar(0, jogador)

    assert 0 not in tabuleiro.movimentos_legais()

    with pytest.raises(ValueError):
        tabuleiro.jogar(0, Tabuleiro.JOGADOR_X)


def test_jogador_invalido():
    tabuleiro = Tabuleiro()

    with pytest.raises(ValueError):
        tabuleiro.jogar(0, 2)


def test_copiar_tabuleiro():
    tabuleiro = Tabuleiro()
    copia = tabuleiro.copiar()

    copia.jogar(0, Tabuleiro.JOGADOR_X)

    assert tabuleiro.tabuleiro[5][0] == Tabuleiro.VAZIO
    assert copia.tabuleiro[5][0] == Tabuleiro.JOGADOR_X


def test_nao_permitir_jogadas_apos_vitoria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 1, 0, 0, 0]
    ])

    assert tabuleiro.vencedor() == Tabuleiro.JOGADOR_X
    assert tabuleiro.movimentos_legais() == []

    with pytest.raises(ValueError):
        tabuleiro.jogar(4, Tabuleiro.JOGADOR_O)


def test_empate():
    tabuleiro_teste = [
        [1, 1, -1, -1, 1, 1, -1],
        [-1, -1, 1, 1, -1, -1, 1],
        [1, 1, -1, -1, 1, 1, -1],
        [-1, -1, 1, 1, -1, -1, 1],
        [1, 1, -1, -1, 1, 1, -1],
        [-1, -1, 1, 1, -1, -1, 1]
    ]

    tabuleiro = Tabuleiro(tabuleiro_teste)

    assert tabuleiro.empate()
    assert tabuleiro.terminou()
    assert tabuleiro.movimentos_legais() == []
