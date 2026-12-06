
from src.game.board import Tabuleiro


def avaliar_janela(janela, jogador):
    adversario = (
        Tabuleiro.JOGADOR_O
        if jogador == Tabuleiro.JOGADOR_X
        else Tabuleiro.JOGADOR_X
    )

    quantidade_jogador = janela.count(jogador)
    quantidade_adversario = janela.count(adversario)
    quantidade_vazios = janela.count(Tabuleiro.VAZIO)

    pontuacao = 0

    # Quatro peças próprias: vitória
    if quantidade_jogador == 4:
        pontuacao += 100000

    # Três peças próprias e uma posição vazia
    elif quantidade_jogador == 3 and quantidade_vazios == 1:
        pontuacao += 100

    # Duas peças próprias e duas posições vazias
    elif quantidade_jogador == 2 and quantidade_vazios == 2:
        pontuacao += 10

    # Três peças adversárias e uma posição vazia: ameaça
    if quantidade_adversario == 3 and quantidade_vazios == 1:
        pontuacao -= 120

    # Quatro peças adversárias
    elif quantidade_adversario == 4:
        pontuacao -= 100000

    return pontuacao


def avaliar_tabuleiro(tabuleiro, jogador):
    adversario = (
        Tabuleiro.JOGADOR_O
        if jogador == Tabuleiro.JOGADOR_X
        else Tabuleiro.JOGADOR_X
    )

    vencedor = tabuleiro.vencedor()

    if vencedor == jogador:
        return 1000000

    if vencedor == adversario:
        return -1000000

    pontuacao = 0

    # Valoriza peças posicionadas no centro
    coluna_central = Tabuleiro.COLUNAS // 2

    pecas_centro = [
        tabuleiro.tabuleiro[linha][coluna_central]
        for linha in range(Tabuleiro.LINHAS)
    ]

    pontuacao += pecas_centro.count(jogador) * 6
    pontuacao -= pecas_centro.count(adversario) * 6

    # Avalia todas as sequências horizontais
    for linha in range(Tabuleiro.LINHAS):
        for coluna in range(Tabuleiro.COLUNAS - 3):
            janela = [
                tabuleiro.tabuleiro[linha][coluna + i]
                for i in range(4)
            ]

            pontuacao += avaliar_janela(janela, jogador)

    # Avalia todas as sequências verticais
    for linha in range(Tabuleiro.LINHAS - 3):
        for coluna in range(Tabuleiro.COLUNAS):
            janela = [
                tabuleiro.tabuleiro[linha + i][coluna]
                for i in range(4)
            ]

            pontuacao += avaliar_janela(janela, jogador)

    # Avalia diagonais descendentes
    for linha in range(Tabuleiro.LINHAS - 3):
        for coluna in range(Tabuleiro.COLUNAS - 3):
            janela = [
                tabuleiro.tabuleiro[linha + i][coluna + i]
                for i in range(4)
            ]

            pontuacao += avaliar_janela(janela, jogador)

    # Avalia diagonais ascendentes
    for linha in range(3, Tabuleiro.LINHAS):
        for coluna in range(Tabuleiro.COLUNAS - 3):
            janela = [
                tabuleiro.tabuleiro[linha - i][coluna + i]
                for i in range(4)
            ]

            pontuacao += avaliar_janela(janela, jogador)

    return pontuacao
