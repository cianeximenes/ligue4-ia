import json
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import streamlit as st

from src.ai.alphabeta import buscar_melhor_jogada as buscar_alphabeta
from src.ai.minimax import buscar_melhor_jogada as buscar_minimax
from src.data.dataset import carregar_posicoes_selecionadas
from src.game.board import Tabuleiro
from src.storage.historico import Historico


ALGORITMOS = {
    "Alfa-beta": buscar_alphabeta,
    "Minimax": buscar_minimax,
}

SIMBOLOS = {
    Tabuleiro.VAZIO: "⚪",
    Tabuleiro.JOGADOR_X: "🔴",
    Tabuleiro.JOGADOR_O: "🟡",
}

NOMES = {
    Tabuleiro.JOGADOR_X: "X 🔴",
    Tabuleiro.JOGADOR_O: "O 🟡",
}

CAMINHO_POSICOES = RAIZ / "data" / "posicoes_selecionadas.json"


def desenhar(tabuleiro):
    vencedora = set(tabuleiro.linha_vencedora() or [])
    linhas = []

    for linha in range(Tabuleiro.LINHAS):
        celulas = []

        for coluna in range(Tabuleiro.COLUNAS):
            fundo = "#2e9e5b" if (linha, coluna) in vencedora else "#1f4e9c"
            peca = SIMBOLOS[tabuleiro.tabuleiro[linha][coluna]]
            celulas.append(
                f"<td style='background:{fundo};font-size:2rem;"
                f"text-align:center;padding:6px'>{peca}</td>"
            )

        linhas.append(f"<tr>{''.join(celulas)}</tr>")

    cabecalho = "".join(
        f"<th style='text-align:center'>{numero}</th>"
        for numero in range(1, Tabuleiro.COLUNAS + 1)
    )

    st.markdown(
        "<table style='width:100%;table-layout:fixed'>"
        f"<tr>{cabecalho}</tr>{''.join(linhas)}</table>",
        unsafe_allow_html=True,
    )


def vence_com(tabuleiro, coluna, jogador):
    copia = tabuleiro.copiar()
    copia.jogar(coluna, jogador)
    return copia.vencedor() == jogador


def explicar(tabuleiro, jogador, resultado, profundidade):
    coluna = resultado["coluna"]
    pontuacao = resultado["pontuacao"]

    if vence_com(tabuleiro, coluna, jogador):
        return "A jogada completa quatro em linha e vence a partida."

    textos = []

    if vence_com(tabuleiro, coluna, -jogador):
        textos.append("A jogada bloqueia uma vitória imediata do adversário.")

    if abs(pontuacao) >= 1000000:
        lances = profundidade - (abs(pontuacao) - 1000000)
        quem = "a IA" if pontuacao > 0 else "o adversário"
        textos.append(
            f"A busca encontrou vitória forçada para {quem} "
            f"em {int(lances)} lance(s), considerando os dois jogadores."
        )
    else:
        textos.append(
            f"Foi escolhida a maior avaliação encontrada ({pontuacao}) "
            f"olhando {profundidade} lance(s) à frente. "
            "Valores maiores favorecem a IA segundo a heurística."
        )

    return " ".join(textos)


def executar_busca(tabuleiro, jogador, algoritmo, profundidade):
    resultado = ALGORITMOS[algoritmo](
        tabuleiro.copiar(), jogador, profundidade
    )
    resultado["explicacao"] = explicar(
        tabuleiro, jogador, resultado, profundidade
    )
    return resultado


def mostrar_metricas(resultado):
    campos = st.columns(4)
    campos[0].metric("Coluna", resultado["coluna"] + 1)
    campos[1].metric("Pontuação", resultado["pontuacao"])
    campos[2].metric("Nós visitados", resultado["nos_visitados"])
    campos[3].metric("Tempo (s)", f"{resultado['tempo_segundos']:.4f}")

    if "cortes" in resultado:
        st.caption(f"Cortes alfa-beta: {resultado['cortes']}")

    st.info(resultado["explicacao"])


def aba_jogar(historico):
    with st.form("nova_partida"):
        algoritmo = st.selectbox("Algoritmo", list(ALGORITMOS))
        profundidade = st.slider("Profundidade", 1, 6, 4)
        lado = st.radio(
            "Quem começa",
            [Tabuleiro.JOGADOR_X, Tabuleiro.JOGADOR_O],
            format_func=lambda j: (
                "Você (X 🔴)" if j == Tabuleiro.JOGADOR_X else "IA (X 🔴)"
            ),
            horizontal=True,
        )
        posicoes = (
            carregar_posicoes_selecionadas(CAMINHO_POSICOES)
            if CAMINHO_POSICOES.exists()
            else []
        )
        inicial = st.selectbox(
            "Posição inicial",
            range(len(posicoes) + 1),
            format_func=lambda i: (
                "Tabuleiro vazio" if i == 0 else f"Posição {i} da base UCI"
            ),
        )

        if st.form_submit_button("Nova partida"):
            anterior = st.session_state.get("partida_id")

            if anterior is not None:
                historico.abandonar_partida(anterior)

            configuracao = {
                "algoritmo": algoritmo,
                "profundidade": profundidade,
                "jogador_humano": lado,
                "jogador_ia": -lado,
            }

            if inicial:
                configuracao["posicao_base"] = inicial
                configuracao["tabuleiro_inicial"] = (
                    posicoes[inicial - 1]["tabuleiro"].tabuleiro
                )

            st.session_state["partida_id"] = historico.criar_partida(
                configuracao
            )
            st.rerun()

    partida_id = st.session_state.get("partida_id")

    if partida_id is None:
        st.write("Configure e inicie uma partida.")
        return

    partida = historico.obter_partida(partida_id)
    configuracao = partida["configuracao"]
    tabuleiro = Tabuleiro(partida["tabuleiro"])
    vez = (
        Tabuleiro.JOGADOR_X
        if partida["total_jogadas"] % 2 == 0
        else Tabuleiro.JOGADOR_O
    )
    ativa = partida["status"] == "em_andamento"

    if ativa and vez == configuracao["jogador_ia"]:
        with st.spinner("IA pensando..."):
            resultado = executar_busca(
                tabuleiro,
                vez,
                configuracao["algoritmo"],
                configuracao["profundidade"],
            )

        historico.registrar_jogada(
            partida_id, resultado["coluna"], vez, resultado
        )
        st.rerun()

    st.subheader(
        f"Partida {partida_id} | {configuracao['algoritmo']} | "
        f"profundidade {configuracao['profundidade']}"
    )

    legais = tabuleiro.movimentos_legais()

    for coluna, area in enumerate(st.columns(Tabuleiro.COLUNAS)):
        if area.button(
            f"⬇ {coluna + 1}",
            key=f"coluna_{coluna}",
            disabled=not ativa or coluna not in legais,
        ):
            historico.registrar_jogada(partida_id, coluna, vez)
            st.rerun()

    desenhar(tabuleiro)

    if partida["status"] == "finalizada":
        if partida["vencedor"] is None:
            st.warning("Empate.")
        elif partida["vencedor"] == configuracao["jogador_humano"]:
            st.success("Você venceu!")
        else:
            st.error("A IA venceu.")
    elif ativa:
        st.write(f"Sua vez: {NOMES[vez]}")
    else:
        st.warning("Partida abandonada.")

    decisoes = [j["metricas"] for j in partida["jogadas"] if j["metricas"]]

    if decisoes:
        st.subheader("Última jogada da IA")
        mostrar_metricas(decisoes[-1])


def aba_analisar(historico):
    if not CAMINHO_POSICOES.exists():
        st.warning(f"Arquivo não encontrado: {CAMINHO_POSICOES}")
        return

    posicoes = carregar_posicoes_selecionadas(CAMINHO_POSICOES)
    indice = st.selectbox(
        "Posição da base UCI",
        range(len(posicoes)),
        format_func=lambda i: f"Posição {i + 1}",
    )
    profundidade = st.slider("Profundidade da análise", 1, 6, 4)
    registro = posicoes[indice]
    tabuleiro = registro["tabuleiro"]
    jogador = registro["proximo_jogador"]

    desenhar(tabuleiro)
    st.caption(
        f"Vez de {NOMES[jogador]} | resultado na base para X: "
        f"{registro['resultado']}"
    )

    if st.button("Comparar Minimax e Alfa-beta"):
        resultados = {}

        for nome in ALGORITMOS:
            with st.spinner(f"Executando {nome}..."):
                resultados[nome] = executar_busca(
                    tabuleiro, jogador, nome, profundidade
                )

        historico.registrar_analise(
            {
                "posicao_base": indice + 1,
                "profundidade": profundidade,
                "jogador": jogador,
                "tabuleiro": tabuleiro.tabuleiro,
            },
            resultados,
        )

        for nome, resultado in resultados.items():
            st.subheader(nome)
            mostrar_metricas(resultado)

        reducao = (
            1
            - resultados["Alfa-beta"]["nos_visitados"]
            / resultados["Minimax"]["nos_visitados"]
        ) * 100
        st.metric("Redução de nós com a poda", f"{reducao:.2f}%")


def mostrar_analises(historico):
    analises = historico.listar_analises()

    if not analises:
        return

    st.subheader("Análises de posições")

    with st.expander(f"{len(analises)} análise(s) registrada(s)"):
        st.json(analises)

    st.download_button(
        "Exportar análises (JSON)",
        json.dumps(analises, ensure_ascii=False, indent=4),
        "analises.json",
        "application/json",
    )


def aba_historico(historico):
    mostrar_analises(historico)
    partidas = historico.listar_partidas()

    if not partidas:
        st.write("Nenhuma partida registrada.")
        return

    st.dataframe(
        [
            {
                "id": p["id"],
                "início (UTC)": p["iniciada_em"],
                "status": p["status"],
                "vencedor": NOMES.get(p["vencedor"], "-"),
                "algoritmo": p["configuracao"].get("algoritmo"),
                "profundidade": p["configuracao"].get("profundidade"),
                "jogadas": p["total_jogadas"],
            }
            for p in partidas
        ],
        hide_index=True,
    )

    numero = st.selectbox("Ver partida", [p["id"] for p in partidas])
    partida = historico.obter_partida(numero)
    desenhar(Tabuleiro(partida["tabuleiro"]))

    with st.expander("Dados completos"):
        st.json(partida)

    with tempfile.TemporaryDirectory() as pasta:
        dados_json = historico.exportar_json(
            Path(pasta) / "historico.json"
        ).read_bytes()
        dados_csv = historico.exportar_csv(
            Path(pasta) / "historico.csv"
        ).read_bytes()

    st.download_button(
        "Exportar JSON", dados_json, "historico.json", "application/json"
    )
    st.download_button(
        "Exportar CSV", dados_csv, "historico.csv", "text/csv"
    )


def main():
    st.set_page_config(page_title="Ligue 4 IA", page_icon="🔴")
    st.title("Ligue 4 com adversário inteligente")
    historico = Historico()
    jogar, analisar, consultar = st.tabs(
        ["Jogar", "Analisar posição", "Histórico"]
    )

    with jogar:
        aba_jogar(historico)

    with analisar:
        aba_analisar(historico)

    with consultar:
        aba_historico(historico)


main()