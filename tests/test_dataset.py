
import pytest
import json

from src.data.dataset import (
    carregar_posicoes_selecionadas,
    converter_registro,
    selecionar_posicoes,
    validar_tabuleiro_dataset,
)


def criar_registro_valido():
    """Cria uma posição simples com quatro peças de cada jogador."""

    tabuleiro = [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, -1, 0, 0, 0, 0, 0],
        [1, -1, 1, -1, 1, -1, 1],
    ]

    conversao = {1: "x", -1: "o", 0: "b"}

    posicoes = []

    for coluna in range(7):
        for linha in range(5, -1, -1):
            posicoes.append(conversao[tabuleiro[linha][coluna]])

    return posicoes + ["draw"]


def test_converter_registro():
    registro = converter_registro(criar_registro_valido())

    assert registro["resultado"] == "draw"
    assert registro["proximo_jogador"] == 1
    assert validar_tabuleiro_dataset(registro["tabuleiro"])


def test_converter_registro_rejeita_quantidade_incorreta():
    with pytest.raises(ValueError):
        converter_registro(["x", "o"])


def test_selecionar_posicoes_reproduzivel():
    registros = list(range(100))

    primeira_selecao = selecionar_posicoes(registros, 20, 42)
    segunda_selecao = selecionar_posicoes(registros, 20, 42)

    assert primeira_selecao == segunda_selecao
    assert len(primeira_selecao) == 20


def test_carregar_posicoes_selecionadas(tmp_path):
    registro = converter_registro(criar_registro_valido())

    dados = {
        "quantidade": 1,
        "posicoes": [
            {
                "id": 1,
                "tabuleiro": registro["tabuleiro"].tabuleiro,
                "resultado": registro["resultado"],
                "proximo_jogador": registro["proximo_jogador"],
            }
        ],
    }

    caminho = tmp_path / "posicoes.json"

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo)

    posicoes = carregar_posicoes_selecionadas(caminho)

    assert len(posicoes) == 1
    assert posicoes[0]["tabuleiro"].tabuleiro == registro["tabuleiro"].tabuleiro
    assert posicoes[0]["resultado"] == "draw"
    assert posicoes[0]["proximo_jogador"] == 1


def test_carregar_posicoes_rejeita_quantidade_incorreta(tmp_path):
    dados = {
        "quantidade": 5,
        "posicoes": [],
    }

    caminho = tmp_path / "posicoes.json"

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo)

    with pytest.raises(ValueError):
        carregar_posicoes_selecionadas(caminho)
