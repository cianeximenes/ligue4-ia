# Ligue 4 com adversário inteligente

Trabalho final de Inteligência Artificial — UFC Campus Crateús (prof. Wellington Franco).
**Opção de projeto: Questão 5 — Ligue 4 com adversário inteligente.**

Jogo completo de Ligue 4 (6 linhas × 7 colunas) contra uma IA que decide por **minimax limitado por profundidade** ou por **minimax com poda alfa-beta**, ambos com a mesma função de avaliação. Posições reais da base UCI Connect-4 alimentam a análise e os experimentos.

## Integrantes

| Nome | Matrícula |
|---|---|
| Antonia Franciane Ferreira Ximenes | 568331 |
| Evelyn Cristine Soares de Sousa | 570369 |
| Kaue Alves de Souza | 573055 |
| Elislandia Aparecida Horlanda da Silva | 565299 |
| Leticia Almeida Lima | 565799 |

## Problema e público-alvo

Escolher a melhor coluna em um jogo determinístico, de soma zero e com informação perfeita. O espaço de estados é grande demais para busca exaustiva em tempo interativo, então a IA busca até uma profundidade fixa e estima o valor dos estados de corte com uma heurística. O público-alvo são estudantes de IA que queiram jogar contra o algoritmo, ver quantos nós cada método visita e comparar minimax com alfa-beta.

## Técnicas

- **Minimax** limitado por profundidade (`src/ai/minimax.py`).
- **Poda alfa-beta** (`src/ai/alphabeta.py`), com contagem de nós e de cortes.
- **Avaliação de corte** (`src/ai/evaluation.py`): janelas de quatro células, ameaças de três peças e peças na coluna central. Vitória e derrota têm valor terminal que domina qualquer avaliação heurística.
- Mesma ordem de sucessores (colunas 1 a 7) e mesmo desempate (primeira coluna com o maior valor) nos dois métodos.

## Fonte dos dados

UCI Connect-4 (John Tromp), CC BY 4.0: https://archive.ics.uci.edu/dataset/26/connect+4 — DOI 10.24432/C59P43.
Detalhes, SHA-256, dicionário de atributos e procedimento de seleção das 20 posições (semente 42) estão em [`DADOS.md`](DADOS.md). A base **não** é usada para treinar modelo: os tabuleiros são entradas do experimento de busca.

## Requisitos

- Python 3.13.5 (versão usada pela equipe, em Windows 11). Os testes e as partidas também foram executados com Python 3.12.3 em Linux.
- Dependências em `requirements.txt` (`streamlit`, `pytest`, `matplotlib`). Versões usadas: Streamlit 1.68.0, pytest 9.2.0 e Matplotlib 3.11.2.

## Instalação

```bash
git clone https://github.com/cianeximenes/ligue4-ia.git
cd ligue4-ia
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows:     .venv\Scripts\activate
pip install -r requirements.txt
```

O arquivo `data/connect-4.data` já está no repositório. Se precisar obtê-lo de novo, siga a seção "Reprodução" do `DADOS.md` e confira o SHA-256.

## Executar a interface

Na raiz do projeto:

```bash
streamlit run src/ui/app.py
```

A interface tem três abas:

1. **Jogar**: escolha o algoritmo (alfa-beta ou minimax), a profundidade (1 a 6), quem começa e a posição inicial (tabuleiro vazio ou uma das 20 posições da base). A interface valida as jogadas (colunas cheias ficam desabilitadas), indica de quem é a vez, destaca a linha vencedora e mostra, a cada jogada da IA, coluna, pontuação, nós visitados, cortes, tempo e uma explicação em texto. "Nova partida" reinicia e marca a partida anterior como abandonada.
2. **Analisar posição**: escolha uma das 20 posições da base e uma profundidade, execute minimax e alfa-beta sobre ela e veja a redução de nós obtida pela poda.
3. **Histórico**: lista as partidas e análises salvas em SQLite, exibe uma partida e exporta tudo em JSON ou CSV.

Profundidades 5 e 6 com minimax puro podem demorar vários segundos por jogada em Python; prefira alfa-beta para jogar com profundidade alta.

## Testes

```bash
python -m pytest
```

São 51 testes: regras do tabuleiro, avaliação, minimax, alfa-beta, importação da base, histórico e os casos de aceitação (vitória nas quatro orientações, coluna cheia, bloqueio após o fim, empate em sequência legal registrada e equivalência dos dois métodos nas profundidades 2, 4 e 5).

## Reproduzir os experimentos

Execute da raiz do projeto:

```bash
python -m experiments.preparar_dataset     # valida a base e seleciona 20 posições (semente 42)
python -m experiments.registrar_indices    # grava os índices das posições na base
python -m experiments.comparar_dataset     # minimax x alfa-beta, profundidades 2, 4 e 5 (cerca de 4 minutos)
python -m experiments.jogar_aleatorio      # 40 partidas do alfa-beta (prof. 4) contra jogador aleatório (cerca de 45 s)
python -m experiments.gerar_grafico       # gera report/tabelas.md e report/figuras/
```

Saídas em `data/`: `posicoes_selecionadas.json`, `indices_selecionados.json`, `resultados_comparacao.json` e `resultados_partidas.json`; os gráficos e tabelas vão para `report/`. A contagem de nós e as jogadas das partidas são determinísticas (reproduzidas em Windows e em Linux); os tempos variam conforme a máquina. Resultados e análise estão em [`report/relatorio_ia.pdf`](report/relatorio_ia.pdf).

## Estrutura

```
src/game/board.py        regras do Ligue 4
src/ai/                  minimax, alfa-beta e avaliação
src/data/dataset.py      importação, validação e seleção das posições
src/storage/historico.py persistência em SQLite e exportação JSON/CSV
src/ui/app.py            interface Streamlit
experiments/             scripts dos experimentos e dos gráficos
tests/                   testes automatizados
data/                    base UCI, posições selecionadas e resultados
report/                  relatório, tabelas e figuras
```

## Limitações

- A função de avaliação é uma heurística simples e a IA não é perfeita: com profundidade limitada, o valor retornado não precisa coincidir com o resultado teórico da base.
- As posições da base têm sempre 8 peças e a vez é do X; elas não cobrem meio ou fim de jogo, nem decisões do O.
- A vitória sobre um adversário aleatório mostra funcionamento, não força de jogo.
- O banco `data/historico.db` é local e não deve ser versionado.

## Licenças e atribuição

Código do projeto: _definir licença_. Dados: Tromp, J. (1995). *Connect-4* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C59P43 (CC BY 4.0).