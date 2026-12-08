import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = PASTA_PROJETO / "data"
PASTA_FIGURAS = PASTA_PROJETO / "report" / "figuras"
CAMINHO_TABELAS = PASTA_PROJETO / "report" / "tabelas.md"

AZUL = "#2a78d6"
LARANJA = "#eb6834"


def carregar(nome):
    with open(PASTA_DADOS / nome, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def media(valores):
    return sum(valores) / len(valores)


def salvar(figura, nome):
    figura.tight_layout()
    figura.savefig(PASTA_FIGURAS / nome, dpi=200)
    plt.close(figura)


def limpar(eixo):
    eixo.spines[["top", "right"]].set_visible(False)
    eixo.grid(axis="y", alpha=0.25)
    eixo.set_axisbelow(True)


def grafico_nos(resultados, profundidades):
    figura, eixos = plt.subplots(
        len(profundidades), 1, figsize=(10, 3.5 * len(profundidades)), squeeze=False
    )

    for eixo, profundidade in zip(eixos[:, 0], profundidades):
        grupo = [r for r in resultados if r["profundidade"] == profundidade]
        posicoes = [r["posicao"] for r in grupo]

        for deslocamento, chave, nome, cor in (
            (-0.2, "minimax", "Minimax", AZUL),
            (0.2, "alphabeta", "Alfa-beta", LARANJA),
        ):
            eixo.bar(
                [p + deslocamento for p in posicoes],
                [r[chave]["nos_visitados"] for r in grupo],
                width=0.38,
                label=nome,
                color=cor,
            )

        eixo.set_title(f"Nós visitados, profundidade {profundidade}", pad=22)
        eixo.set_xlabel("Posição")
        eixo.set_ylabel("Nós")
        eixo.set_xticks(posicoes)
        eixo.legend(
            frameon=False, ncol=2, loc="lower right", bbox_to_anchor=(1, 1)
        )
        limpar(eixo)

    salvar(figura, "nos_por_posicao.png")


def grafico_tempo(resultados, profundidades):
    figura, eixo = plt.subplots(figsize=(7, 4))

    for deslocamento, chave, nome, cor in (
        (-0.2, "minimax", "Minimax", AZUL),
        (0.2, "alphabeta", "Alfa-beta", LARANJA),
    ):
        valores = [
            media([
                r[chave]["tempo_segundos"]
                for r in resultados
                if r["profundidade"] == p
            ])
            for p in profundidades
        ]
        barras = eixo.bar(
            [i + deslocamento for i in range(len(profundidades))],
            valores,
            width=0.38,
            label=nome,
            color=cor,
        )
        eixo.bar_label(barras, fmt="%.3f s", padding=2)

    eixo.set_xticks(
        range(len(profundidades)),
        [f"Profundidade {p}" for p in profundidades],
    )
    eixo.set_ylabel("Tempo médio por decisão (s)")
    eixo.legend(frameon=False)
    limpar(eixo)
    salvar(figura, "tempo_medio.png")


def grafico_partidas(partidas):
    figura, eixo = plt.subplots(figsize=(10, 4))

    for ia, nome, cor in ((1, "IA como X", AZUL), (-1, "IA como O", LARANJA)):
        grupo = [p for p in partidas if p["jogador_ia"] == ia]
        eixo.bar(
            [p["partida"] for p in grupo],
            [p["total_jogadas"] for p in grupo],
            label=nome,
            color=cor,
        )

    eixo.set_xlabel("Partida")
    eixo.set_ylabel("Total de jogadas")
    eixo.legend(frameon=False, ncol=2, loc="lower right", bbox_to_anchor=(1, 1))
    limpar(eixo)
    salvar(figura, "duracao_partidas.png")


def tabelas(comparacao, partidas):
    resultados = comparacao["resultados"]
    linhas = [
        "## Minimax x Alfa-beta",
        "",
        "| Profundidade | Nós médios Minimax | Nós médios Alfa-beta "
        "| Redução média | Redução (mín. a máx.) | Tempo médio Minimax (s) "
        "| Tempo médio Alfa-beta (s) | Mesma pontuação | Mesma jogada |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for p in sorted({r["profundidade"] for r in resultados}):
        grupo = [r for r in resultados if r["profundidade"] == p]
        reducoes = [r["reducao_nos_percentual"] for r in grupo]
        linhas.append(
            f"| {p} "
            f"| {media([r['minimax']['nos_visitados'] for r in grupo]):.1f} "
            f"| {media([r['alphabeta']['nos_visitados'] for r in grupo]):.1f} "
            f"| {media(reducoes):.2f}% "
            f"| {min(reducoes):.2f}% a {max(reducoes):.2f}% "
            f"| {media([r['minimax']['tempo_segundos'] for r in grupo]):.3f} "
            f"| {media([r['alphabeta']['tempo_segundos'] for r in grupo]):.3f} "
            f"| {sum(r['mesma_pontuacao'] for r in grupo)}/{len(grupo)} "
            f"| {sum(r['mesma_jogada'] for r in grupo)}/{len(grupo)} |"
        )

    linhas += [
        "",
        "## Partidas contra jogador aleatório",
        "",
        "| Lado | Partidas | Vitórias | Derrotas | Empates "
        "| Tempo médio por decisão (s) | Nós médios por decisão |",
        "|---|---|---|---|---|---|---|",
    ]

    for chave, nome in (
        ("ia_como_x", "IA como X"),
        ("ia_como_o", "IA como O"),
        ("geral", "Geral"),
    ):
        r = partidas["resumo"][chave]
        linhas.append(
            f"| {nome} | {r['partidas']} | {r['vitorias']} | {r['derrotas']} "
            f"| {r['empates']} | {r['tempo_medio_decisao']:.3f} "
            f"| {r['nos_medios_decisao']:.1f} |"
        )

    linhas += [
        "",
        "## Divergências entre a avaliação e a base UCI",
        "",
        "| Posição | Profundidade | Resultado UCI (X) | Pontuação |",
        "|---|---|---|---|",
    ]

    for r in resultados:
        pontos = r["alphabeta"]["pontuacao"]
        original = r["resultado_original"]

        if (original == "win" and pontos < 0) or (
            original == "loss" and pontos > 0
        ):
            linhas.append(
                f"| {r['posicao']} | {r['profundidade']} "
                f"| {original} | {pontos} |"
            )

    CAMINHO_TABELAS.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main():
    comparacao = carregar("resultados_comparacao.json")
    partidas = carregar("resultados_partidas.json")
    resultados = comparacao["resultados"]
    profundidades = sorted({r["profundidade"] for r in resultados})
    PASTA_FIGURAS.mkdir(parents=True, exist_ok=True)

    grafico_nos(resultados, profundidades)
    grafico_tempo(resultados, profundidades)
    grafico_partidas(partidas["partidas"])
    tabelas(comparacao, partidas)

    print(f"Figuras em: {PASTA_FIGURAS}")
    print(f"Tabelas em: {CAMINHO_TABELAS}")


if __name__ == "__main__":
    main()