
import json
from pathlib import Path

from src.ai.minimax import buscar_melhor_jogada as buscar_minimax
from src.ai.alphabeta import buscar_melhor_jogada as buscar_alphabeta
from src.data.dataset import carregar_posicoes_selecionadas


PASTA_PROJETO = Path(__file__).resolve().parent.parent

CAMINHO_POSICOES = (
    PASTA_PROJETO / "data" / "posicoes_selecionadas.json"
)

CAMINHO_RESULTADOS = (
    PASTA_PROJETO / "data" / "resultados_comparacao.json"
)

PROFUNDIDADES = [2, 4, 5]


def comparar_dataset():
    """Compara Minimax e Alfa-beta nas posições selecionadas da UCI."""

    if not CAMINHO_POSICOES.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {CAMINHO_POSICOES}"
        )

    print("Carregando posições selecionadas...")

    posicoes = carregar_posicoes_selecionadas(CAMINHO_POSICOES)

    with open(CAMINHO_POSICOES, "r", encoding="utf-8") as arquivo:
        dados_base = json.load(arquivo)

    resultados = []

    print(f"Posições carregadas: {len(posicoes)}")

    for profundidade in PROFUNDIDADES:
        print("\n" + "=" * 65)
        print(f"PROFUNDIDADE: {profundidade}")
        print("=" * 65)

        for numero, registro in enumerate(posicoes, start=1):
            tabuleiro = registro["tabuleiro"]
            jogador = registro["proximo_jogador"]

            resultado_minimax = buscar_minimax(
                tabuleiro,
                jogador,
                profundidade,
            )

            resultado_alphabeta = buscar_alphabeta(
                tabuleiro,
                jogador,
                profundidade,
            )

            nos_minimax = resultado_minimax["nos_visitados"]
            nos_alphabeta = resultado_alphabeta["nos_visitados"]

            if nos_minimax > 0:
                reducao_nos = (
                    1 - nos_alphabeta / nos_minimax
                ) * 100
            else:
                reducao_nos = 0

            mesma_pontuacao = (
                resultado_minimax["pontuacao"]
                == resultado_alphabeta["pontuacao"]
            )

            mesma_jogada = (
                resultado_minimax["coluna"]
                == resultado_alphabeta["coluna"]
            )

            dados_resultado = {
                "posicao": numero,
                "resultado_original": registro["resultado"],
                "proximo_jogador": jogador,
                "profundidade": profundidade,
                "minimax": resultado_minimax,
                "alphabeta": resultado_alphabeta,
                "reducao_nos_percentual": round(reducao_nos, 2),
                "mesma_pontuacao": mesma_pontuacao,
                "mesma_jogada": mesma_jogada,
            }

            resultados.append(dados_resultado)

            print(
                f"Posição {numero:02d} | "
                f"Minimax: {nos_minimax} nós | "
                f"Alfa-beta: {nos_alphabeta} nós | "
                f"Redução: {reducao_nos:.2f}% | "
                f"Mesma pontuação: {mesma_pontuacao}"
            )

    # Calcula as métricas gerais.
    reducoes = [
        resultado["reducao_nos_percentual"]
        for resultado in resultados
    ]

    pontuacoes_iguais = sum(
        resultado["mesma_pontuacao"]
        for resultado in resultados
    )

    jogadas_iguais = sum(
        resultado["mesma_jogada"]
        for resultado in resultados
    )

    tempo_minimax = sum(
        resultado["minimax"]["tempo_segundos"]
        for resultado in resultados
    )

    tempo_alphabeta = sum(
        resultado["alphabeta"]["tempo_segundos"]
        for resultado in resultados
    )

    resumo = {
        "total_comparacoes": len(resultados),
        "media_reducao_nos_percentual": round(
            sum(reducoes) / len(reducoes), 2
        ),
        "pontuacoes_iguais": pontuacoes_iguais,
        "jogadas_iguais": jogadas_iguais,
        "tempo_total_minimax": round(tempo_minimax, 6),
        "tempo_total_alphabeta": round(tempo_alphabeta, 6),
    }

    arquivo_resultados = {
        "base_original": dados_base["base_original"],
        "sha256_base": dados_base["sha256_base"],
        "semente": dados_base["semente"],
        "resumo": resumo,
        "resultados": resultados,
    }

    with open(
        CAMINHO_RESULTADOS,
        "w",
        encoding="utf-8",
    ) as arquivo:
        json.dump(
            arquivo_resultados,
            arquivo,
            ensure_ascii=False,
            indent=4,
        )

    print("\n" + "=" * 65)
    print("RESUMO GERAL")
    print("=" * 65)

    print(f"Total de comparações: {resumo['total_comparacoes']}")
    print(
        "Redução média de nós: "
        f"{resumo['media_reducao_nos_percentual']}%"
    )
    print(
        f"Pontuações iguais: "
        f"{pontuacoes_iguais}/{len(resultados)}"
    )
    print(
        f"Jogadas iguais: "
        f"{jogadas_iguais}/{len(resultados)}"
    )
    print(f"Tempo total Minimax: {tempo_minimax:.6f} s")
    print(f"Tempo total Alfa-beta: {tempo_alphabeta:.6f} s")

    print("\nExperimento concluído!")
    print(f"Resultados salvos em: {CAMINHO_RESULTADOS}")


if __name__ == "__main__":
    comparar_dataset()
    