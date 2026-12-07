import json

import pytest

from src.storage.historico import Historico


@pytest.fixture
def historico(tmp_path):
    return Historico(tmp_path / "teste.db")


def test_partida_completa(historico, tmp_path):
    numero = historico.criar_partida({"algoritmo": "alphabeta", "profundidade": 4})

    for indice, coluna in enumerate([0, 1, 0, 1, 0, 1, 0]):
        historico.registrar_jogada(numero, coluna, 1 if indice % 2 == 0 else -1)

    partida = historico.obter_partida(numero)

    assert partida["status"] == "finalizada"
    assert partida["vencedor"] == 1
    assert partida["total_jogadas"] == 7

    with pytest.raises(ValueError):
        historico.registrar_jogada(numero, 2, -1)

    destino = historico.exportar_json(tmp_path / "saida.json")
    assert len(json.loads(destino.read_text(encoding="utf-8"))) == 1
    assert len(historico.exportar_csv(tmp_path / "saida.csv").read_text(encoding="utf-8").splitlines()) == 8


def test_jogada_invalida_nao_e_salva(historico):
    numero = historico.criar_partida({})

    with pytest.raises(ValueError):
        historico.registrar_jogada(numero, 9, 1)

    with pytest.raises(ValueError):
        historico.registrar_jogada(numero, 0, -1)

    assert historico.obter_partida(numero)["total_jogadas"] == 0


def test_abandono(historico):
    numero = historico.criar_partida({})
    historico.abandonar_partida(numero)

    assert historico.listar_partidas()[0]["status"] == "abandonada"


def test_posicao_inicial_e_analise(historico):
    tabuleiro = [[0] * 7 for _ in range(6)]
    tabuleiro[5] = [1, -1, 1, -1, 0, 0, 0]
    numero = historico.criar_partida({"tabuleiro_inicial": tabuleiro})
    historico.registrar_jogada(numero, 4, 1)

    assert historico.obter_partida(numero)["tabuleiro"][5][:5] == [1, -1, 1, -1, 1]

    historico.registrar_analise({"profundidade": 2}, {"coluna": 3})

    assert historico.listar_analises()[0]["resultados"] == {"coluna": 3}