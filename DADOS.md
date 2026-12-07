# Dados

## Base utilizada

| Campo | Valor |
|---|---|
| Nome | Connect-4 (Connect-4 opening database) |
| Responsável | John Tromp |
| Repositório | UCI Machine Learning Repository |
| URL | https://archive.ics.uci.edu/dataset/26/connect+4 |
| DOI | 10.24432/C59P43 |
| Data de acesso | 05/12/2026 |
| Condições de uso | Creative Commons Attribution 4.0 (CC BY 4.0) |
| Arquivos utilizados | `data/connect-4.data`, `data/connect+4/connect-4.names` |
| Tamanho de `connect-4.data` | 5.968.100 bytes (67.557 registros, 43 campos cada) |
| SHA-256 de `connect-4.data` | `063152e6eadbb424c7ef4645df76e493a43812edd9c992400983da4fa54f8cba` |

Citação: Tromp, J. (1995). Connect-4 [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C59P43

## Conteúdo

Posições legais com 8 peças em que nenhum jogador venceu e a próxima jogada não é forçada.

| Etapa | Registros |
|---|---|
| Base original | 67.557 |
| Após validação | 67.557 |
| Recorte de avaliação | 20 |

Distribuição das classes na base: 44.473 `win` (65,83%), 16.635 `loss` (24,62%) e 6.449 `draw` (9,55%).

Distribuição no recorte: 11 `win`, 8 `loss` e 1 `draw`.

A base não possui valores ausentes.

## Dicionário de atributos

| Atributo | Descrição | Valores |
|---|---|---|
| 1 a 42 | Casas `a1` a `g6`, coluna por coluna, com a linha 1 na base | `x`, `o`, `b` |
| 43 | Resultado teórico para o primeiro jogador (X) | `win`, `loss`, `draw` |

## Transformações

- `x` vira `1`, `o` vira `-1` e `b` vira `0`.
- O registro linear é convertido em uma matriz de 6 linhas por 7 colunas, com a linha 0 no topo.
- O jogador da vez é X em todas as posições.

## Validação

Cada registro precisa ter 43 campos, símbolos e classe conhecidos, 4 peças de cada jogador, nenhuma peça flutuando e nenhum vencedor. Um registro inválido interrompe a importação com a indicação da linha; não há exclusão silenciosa.

## Seleção das posições

Amostragem aleatória sem reposição de 20 registros com `random.Random(42)`, sem estratificação por classe. O resultado é salvo em `data/posicoes_selecionadas.json`.

O índice de cada posição é o número da linha em `connect-4.data`, contado a partir de 0. Os índices sorteados ficam em `data/indices_selecionados.json`, gerado com:

```
python -m experiments.registrar_indices
```

A amostragem é sem reposição e a base não repete posições, então as 20 posições são distintas.

## Limitações

- Só há posições com 8 peças. A base não cobre o meio nem o fim da partida.
- Em todas as posições a vez é do X, então a base não testa decisões do O.
- O recorte tem só 20 posições e apenas 1 empate, então os resultados por classe têm pouco poder estatístico.
- O rótulo é o resultado com jogo perfeito dos dois lados. Uma busca de profundidade limitada não precisa acertá-lo, e as divergências estão em `report/tabelas.md`.
- A base não foi usada para treinar modelo; as posições são entradas do experimento de busca.

## Reprodução

1. Baixar o pacote na URL acima e extrair `connect-4.data` para a pasta `data/`.
2. Executar na raiz do projeto:

```
python -m experiments.preparar_dataset
python -m experiments.registrar_indices
```

3. Conferir se o SHA-256 exibido é igual ao registrado neste documento.