
class Tabuleiro:
    LINHAS = 6
    COLUNAS = 7

    VAZIO = 0
    JOGADOR_X = 1
    JOGADOR_O = -1

    DIRECOES = [
        (0, 1),   # Horizontal
        (1, 0),   # Vertical
        (1, 1),   # Diagonal descendente
        (1, -1)   # Diagonal ascendente
    ]

    def __init__(self, tabuleiro=None):
        if tabuleiro is None:
            self.tabuleiro = [
                [self.VAZIO for _ in range(self.COLUNAS)]
                for _ in range(self.LINHAS)
            ]
        else:
            if len(tabuleiro) != self.LINHAS:
                raise ValueError("O tabuleiro deve ter 6 linhas.")

            if any(len(linha) != self.COLUNAS for linha in tabuleiro):
                raise ValueError("O tabuleiro deve ter 7 colunas.")

            if any(
                isinstance(celula, bool)
                or celula not in (self.VAZIO, self.JOGADOR_X, self.JOGADOR_O)
                for linha in tabuleiro
                for celula in linha
            ):
                raise ValueError("O tabuleiro contém valores inválidos.")

            self.tabuleiro = [linha[:] for linha in tabuleiro]

    def movimentos_legais(self):
        if self.terminou():
            return []

        return [
            coluna
            for coluna in range(self.COLUNAS)
            if self.tabuleiro[0][coluna] == self.VAZIO
        ]

    def jogar(self, coluna, jogador):
        if isinstance(coluna, bool) or not isinstance(coluna, int):
            raise ValueError("A coluna deve ser um número inteiro.")

        if not 0 <= coluna < self.COLUNAS:
            raise ValueError("Coluna fora dos limites do tabuleiro.")

        if isinstance(jogador, bool) or jogador not in (
            self.JOGADOR_X, self.JOGADOR_O
        ):
            raise ValueError("Jogador inválido.")

        if self.terminou():
            raise ValueError("A partida já terminou.")

        if coluna not in self.movimentos_legais():
            raise ValueError("A coluna escolhida está cheia.")

        for linha in range(self.LINHAS - 1, -1, -1):
            if self.tabuleiro[linha][coluna] == self.VAZIO:
                self.tabuleiro[linha][coluna] = jogador
                return linha, coluna

    def linha_vencedora(self):
        for linha in range(self.LINHAS):
            for coluna in range(self.COLUNAS):
                jogador = self.tabuleiro[linha][coluna]

                if jogador == self.VAZIO:
                    continue

                for direcao_linha, direcao_coluna in self.DIRECOES:
                    sequencia = []

                    for i in range(4):
                        nova_linha = linha + direcao_linha * i
                        nova_coluna = coluna + direcao_coluna * i

                        if not (
                            0 <= nova_linha < self.LINHAS
                            and 0 <= nova_coluna < self.COLUNAS
                        ):
                            break

                        if self.tabuleiro[nova_linha][nova_coluna] != jogador:
                            break

                        sequencia.append((nova_linha, nova_coluna))

                    if len(sequencia) == 4:
                        return sequencia

        return None

    def vencedor(self):
        sequencia = self.linha_vencedora()

        if sequencia is None:
            return None

        linha, coluna = sequencia[0]
        return self.tabuleiro[linha][coluna]

    def empate(self):
        return (
            self.vencedor() is None
            and all(
                self.tabuleiro[0][coluna] != self.VAZIO
                for coluna in range(self.COLUNAS)
            )
        )

    def terminou(self):
        return self.vencedor() is not None or self.empate()

    def copiar(self):
        return Tabuleiro(self.tabuleiro)
