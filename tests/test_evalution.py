
from src.game.board import Tabuleiro
from src.ai.evaluation import avaliar_tabuleiro, avaliar_janela


def test_janela_com_quatro_pecas_proprias():
    janela = [1, 1, 1, 1]

    assert avaliar_janela(janela, 1) == 100000


def test_janela_com_tres_pecas_proprias():
    janela = [1, 1, 1, 0]

    assert avaliar_janela(janela, 1) == 100


def test_janela_com_ameaca_adversaria():
    janela = [-1, -1, -1, 0]

    assert avaliar_janela(janela, 1) == -120


def test_vitoria_propria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 1, 1, 0, 0, 0]
    ])

    assert avaliar_tabuleiro(tabuleiro, 1) == 1000000


def test_vitoria_adversaria():
    tabuleiro = Tabuleiro([
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [-1, -1, -1, -1, 0, 0, 0]
    ])

    assert avaliar_tabuleiro(tabuleiro, 1) == -1000000
