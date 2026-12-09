## Minimax x Alfa-beta

| Profundidade | Nós médios Minimax | Nós médios Alfa-beta | Redução média | Redução (mín. a máx.) | Tempo médio Minimax (s) | Tempo médio Alfa-beta (s) | Mesma pontuação | Mesma jogada |
|---|---|---|---|---|---|---|---|---|
| 2 | 56.0 | 37.8 | 32.54% | 12.50% a 53.57% | 0.014 | 0.009 | 20/20 | 20/20 |
| 4 | 2725.9 | 716.9 | 73.72% | 64.05% a 90.54% | 1.312 | 0.332 | 20/20 | 20/20 |
| 5 | 18643.1 | 3139.8 | 83.21% | 73.71% a 94.40% | 8.403 | 1.439 | 20/20 | 20/20 |

## Partidas contra jogador aleatório

| Lado | Partidas | Vitórias | Derrotas | Empates | Tempo médio por decisão (s) | Nós médios por decisão |
|---|---|---|---|---|---|---|
| IA como X | 20 | 20 | 0 | 0 | 0.205 | 601.0 |
| IA como O | 20 | 20 | 0 | 0 | 0.145 | 618.4 |
| Geral | 40 | 40 | 0 | 0 | 0.174 | 609.9 |

## Divergências entre a avaliação e a base UCI

| Posição | Profundidade | Resultado UCI (X) | Pontuação |
|---|---|---|---|
| 2 | 2 | loss | 110 |
| 17 | 2 | win | -16 |
| 19 | 2 | loss | 40 |
| 20 | 2 | loss | 4 |
| 2 | 4 | loss | 30 |
| 3 | 4 | loss | 8 |
| 8 | 4 | loss | 6 |
| 16 | 4 | loss | 4 |
| 17 | 4 | win | -90 |
| 19 | 4 | loss | 14 |
| 20 | 4 | loss | 10 |
| 2 | 5 | loss | 140 |
| 3 | 5 | loss | 46 |
| 8 | 5 | loss | 46 |
| 16 | 5 | loss | 30 |
| 18 | 5 | loss | 34 |
| 19 | 5 | loss | 140 |
| 20 | 5 | loss | 40 |
