import json
import platform
import random
from pathlib import Path

from src.ai.alphabeta import buscar_melhor_jogada
from src.game.board import Tabuleiro


PASTA_PROJETO = Path(__file__).resolve().parent.parent

CAMINHO_RESULTADOS = PASTA_PROJETO / "data" / "resultados_partidas.json"

PROFUNDIDADE = 4
TOTAL_PARTIDAS = 40


def jogar_partida(numero, jogador_ia, semente):
    tabuleiro = Tabuleiro()
    gerador = random.Random(semente)
    jogador_atual = Tabuleiro.JOGADOR_X
    jogadas = []
    decisoes = []

    while not tabuleiro.terminou():
        if jogador_atual == jogador_ia:
            resultado = buscar_melhor_jogada(
                tabuleiro.copiar(),
                jogador_atual,
                PROFUNDIDADE,
            )
            coluna = resultado["coluna"]
            decisoes.append({
                "coluna": coluna,
                "pontuacao": resultado["pontuacao"],
                "nos_visitados": resultado["nos_visitados"],
                "tempo_segundos": resultado["tempo_segundos"],
            })
        else:
            coluna = gerador.choice(tabuleiro.movimentos_legais())

        tabuleiro.jogar(coluna, jogador_atual)
        jogadas.append(coluna)
        jogador_atual = -jogador_atual

    vencedor = tabuleiro.vencedor()

    if vencedor is None:
        desfecho = "empate"
    elif vencedor == jogador_ia:
        desfecho = "vitoria"
    else:
        desfecho = "derrota"

    return {
        "partida": numero,
        "semente": semente,
        "jogador_ia": jogador_ia,
        "ia_comeca": jogador_ia == Tabuleiro.JOGADOR_X,
        "desfecho": desfecho,
        "total_jogadas": len(jogadas),
        "jogadas": jogadas,
        "tempo_total_ia": sum(d["tempo_segundos"] for d in decisoes),
        "nos_totais_ia": sum(d["nos_visitados"] for d in decisoes),
        "decisoes": decisoes,
        "tabuleiro_final": tabuleiro.tabuleiro,
    }


def resumir(partidas):
    total_decisoes = sum(len(p["decisoes"]) for p in partidas)
    tempo_total = sum(p["tempo_total_ia"] for p in partidas)
    nos_totais = sum(p["nos_totais_ia"] for p in partidas)

    return {
        "partidas": len(partidas),
        "vitorias": sum(p["desfecho"] == "vitoria" for p in partidas),
        "derrotas": sum(p["desfecho"] == "derrota" for p in partidas),
        "empates": sum(p["desfecho"] == "empate" for p in partidas),
        "tempo_total_ia": round(tempo_total, 6),
        "tempo_medio_decisao": round(tempo_total / total_decisoes, 6),
        "nos_medios_decisao": round(nos_totais / total_decisoes, 2),
    }


def executar_experimento():
    partidas = []
    metade = TOTAL_PARTIDAS // 2

    for indice in range(TOTAL_PARTIDAS):
        jogador_ia = (
            Tabuleiro.JOGADOR_X if indice < metade else Tabuleiro.JOGADOR_O
        )
        partida = jogar_partida(indice + 1, jogador_ia, indice)
        partidas.append(partida)

        lado = "X" if jogador_ia == Tabuleiro.JOGADOR_X else "O"
        print(
            f"Partida {partida['partida']:02d} | IA: {lado} | "
            f"{partida['desfecho']} | "
            f"{partida['total_jogadas']} jogadas | "
            f"{partida['tempo_total_ia']:.4f} s"
        )

    resumo = {
        "geral": resumir(partidas),
        "ia_como_x": resumir(partidas[:metade]),
        "ia_como_o": resumir(partidas[metade:]),
    }

    arquivo_resultados = {
        "algoritmo": "alphabeta",
        "profundidade": PROFUNDIDADE,
        "adversario": "aleatorio",
        "ambiente": {
            "python": platform.python_version(),
            "sistema": platform.platform(),
            "processador": platform.processor(),
        },
        "resumo": resumo,
        "partidas": partidas,
    }

    CAMINHO_RESULTADOS.parent.mkdir(parents=True, exist_ok=True)

    with open(CAMINHO_RESULTADOS, "w", encoding="utf-8") as arquivo:
        json.dump(arquivo_resultados, arquivo, ensure_ascii=False, indent=4)

    for nome, dados in resumo.items():
        print(f"\n{nome}")
        for chave, valor in dados.items():
            print(f"  {chave}: {valor}")

    print(f"\nResultados salvos em: {CAMINHO_RESULTADOS}")


if __name__ == "__main__":
    executar_experimento()