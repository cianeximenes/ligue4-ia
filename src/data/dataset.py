
import csv
import random
import json

from src.game.board import Tabuleiro


RESULTADOS_VALIDOS = {"win", "loss", "draw"}

CONVERSAO_PECA = {
    "x": Tabuleiro.JOGADOR_X,
    "o": Tabuleiro.JOGADOR_O,
    "b": Tabuleiro.VAZIO,
}


def validar_tabuleiro_dataset(tabuleiro):
    """Verifica se uma posição da base representa um tabuleiro válido."""

    pecas_x = 0
    pecas_o = 0

    for linha in range(Tabuleiro.LINHAS):
        for coluna in range(Tabuleiro.COLUNAS):
            peca = tabuleiro.tabuleiro[linha][coluna]

            if peca == Tabuleiro.JOGADOR_X:
                pecas_x += 1
            elif peca == Tabuleiro.JOGADOR_O:
                pecas_o += 1

    if pecas_x != 4 or pecas_o != 4:
        raise ValueError("A posição deve conter quatro peças de cada jogador.")

    # Verifica se as peças respeitam a gravidade.
    for coluna in range(Tabuleiro.COLUNAS):
        encontrou_vazio = False

        for linha in range(Tabuleiro.LINHAS - 1, -1, -1):
            peca = tabuleiro.tabuleiro[linha][coluna]

            if peca == Tabuleiro.VAZIO:
                encontrou_vazio = True
            elif encontrou_vazio:
                raise ValueError("A posição possui peças flutuando.")

    if tabuleiro.vencedor() is not None:
        raise ValueError("A posição já possui um vencedor.")

    return True


def converter_registro(valores):
    """Converte um registro da UCI em um tabuleiro do projeto."""

    if len(valores) != 43:
        raise ValueError("O registro deve possuir 42 posições e um resultado.")

    valores = [valor.strip().lower() for valor in valores]

    posicoes = valores[:42]
    resultado = valores[42]

    if resultado not in RESULTADOS_VALIDOS:
        raise ValueError("Resultado inválido na base de dados.")

    if any(peca not in CONVERSAO_PECA for peca in posicoes):
        raise ValueError("A base contém uma peça desconhecida.")

    matriz = []

    for linha in range(Tabuleiro.LINHAS):
        nova_linha = []

        for coluna in range(Tabuleiro.COLUNAS):
            indice = coluna * Tabuleiro.LINHAS + (
                Tabuleiro.LINHAS - 1 - linha
            )

            nova_linha.append(CONVERSAO_PECA[posicoes[indice]])

        matriz.append(nova_linha)

    tabuleiro = Tabuleiro(matriz)

    validar_tabuleiro_dataset(tabuleiro)

    return {
        "tabuleiro": tabuleiro,
        "resultado": resultado,
        "proximo_jogador": Tabuleiro.JOGADOR_X,
    }


def carregar_base(caminho):
    """Lê todos os registros válidos do arquivo da UCI."""

    registros = []

    with open(caminho, "r", encoding="utf-8", newline="") as arquivo:
        leitor = csv.reader(arquivo)

        for numero_linha, valores in enumerate(leitor, start=1):
            if not valores:
                continue

            try:
                registro = converter_registro(valores)
                registros.append(registro)

            except ValueError as erro:
                raise ValueError(
                    f"Erro na linha {numero_linha}: {erro}"
                ) from erro

    return registros


def selecionar_posicoes(registros, quantidade=20, semente=42):
    """Seleciona posições aleatórias de maneira reproduzível."""

    if not isinstance(quantidade, int) or isinstance(quantidade, bool):
        raise ValueError("A quantidade deve ser um número inteiro.")

    if quantidade < 1 or quantidade > len(registros):
        raise ValueError("Quantidade de posições inválida.")

    gerador = random.Random(semente)

    return gerador.sample(registros, quantidade)


def carregar_posicoes_selecionadas(caminho):
    """Carrega e valida as posições salvas em JSON."""

    with open(caminho, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    posicoes = dados.get("posicoes")

    if not isinstance(posicoes, list):
        raise ValueError("Lista de posições inválida.")

    if dados.get("quantidade") != len(posicoes):
        raise ValueError("Quantidade de posições inconsistente.")

    registros = []

    for posicao in posicoes:
        matriz = posicao.get("tabuleiro")
        resultado = posicao.get("resultado")
        proximo_jogador = posicao.get("proximo_jogador")

        if resultado not in RESULTADOS_VALIDOS:
            raise ValueError("Resultado inválido.")

        if proximo_jogador != Tabuleiro.JOGADOR_X:
            raise ValueError("Próximo jogador inválido.")

        tabuleiro = Tabuleiro(matriz)

        validar_tabuleiro_dataset(tabuleiro)

        registros.append({
            "tabuleiro": tabuleiro,
            "resultado": resultado,
            "proximo_jogador": proximo_jogador,
        })

    return registros

