# Uso de ferramentas

## Bibliotecas e tecnologias

| Biblioteca | Versão usada | Finalidade |
|---|---|---|
| Python | 3.13.5 | Linguagem de programação |
| Streamlit | 1.68.0 | Interface web |
| Matplotlib | 3.11.2 | Gráficos do relatório |
| Pytest | 9.2.0 | Testes automatizados |
| SQLite3 | Biblioteca padrão | Persistência dos dados |

O núcleo dos algoritmos (minimax, alfa-beta e função de avaliação) e as regras do jogo não usam biblioteca externa.

## Dados externos

UCI Connect-4 (Tromp, 1995), CC BY 4.0. Ver `DADOS.md`.

## Ferramentas generativas

Foi usado o Claude (Anthropic) como assistente de programação e de documentação.

| Parte | Uso |
|---|---|
| Lógica do jogo, algoritmos de busca, heurística de avaliação e pré-processamento | Autoria própria, sem ferramenta generativa |
| Utilitários, interface, scripts experimentais e suíte de testes | Implementação própria com suporte pontual de IA generativa |
| Documentação e análise de resultados | Escrita própria com apoio de IA generativa na revisão de rascunhos e formatação de tabelas |

As sugestões da ferramenta foram avaliadas pela equipe, que fez as adaptações necessárias e ficou responsável pela integração e validação.

## Verificação feita pela equipe

- Os testes automatizados foram executados na máquina da equipe (51 aprovados).
- Os experimentos de comparação (profundidades 2, 4 e 5) e as 40 partidas foram executados na máquina da equipe, e os resultados foram salvos em `data/`.
- O SHA-256 da base e o número de registros (67.557) foram conferidos.
- A interface foi executada e testada manualmente.

A equipe responde pelo código e pelas conclusões do trabalho.