import csv
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from src.game.board import Tabuleiro


CAMINHO_PADRAO = (
    Path(__file__).resolve().parents[2] / "data" / "historico.db"
)

ESQUEMA = """
CREATE TABLE IF NOT EXISTS partidas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    iniciada_em TEXT NOT NULL,
    finalizada_em TEXT,
    configuracao TEXT NOT NULL,
    vencedor INTEGER,
    status TEXT NOT NULL DEFAULT 'em_andamento'
);

CREATE TABLE IF NOT EXISTS jogadas (
    partida_id INTEGER NOT NULL
        REFERENCES partidas(id) ON DELETE CASCADE,
    ordem INTEGER NOT NULL,
    jogador INTEGER NOT NULL,
    coluna INTEGER NOT NULL,
    metricas TEXT,
    registrada_em TEXT NOT NULL,
    PRIMARY KEY (partida_id, ordem)
);

CREATE TABLE IF NOT EXISTS analises (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    executada_em TEXT NOT NULL,
    entrada TEXT NOT NULL,
    resultados TEXT NOT NULL
);
"""


def agora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Historico:
    def __init__(self, caminho=CAMINHO_PADRAO):
        self.caminho = Path(caminho)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)

        with self._conectar() as conexao:
            conexao.executescript(ESQUEMA)

    @contextmanager
    def _conectar(self):
        conexao = sqlite3.connect(self.caminho)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")

        try:
            with conexao:
                yield conexao
        finally:
            conexao.close()

    def criar_partida(self, configuracao):
        with self._conectar() as conexao:
            cursor = conexao.execute(
                "INSERT INTO partidas (iniciada_em, configuracao) "
                "VALUES (?, ?)",
                (agora(), json.dumps(configuracao, ensure_ascii=False)),
            )
            return cursor.lastrowid

    def registrar_jogada(self, partida_id, coluna, jogador, metricas=None):
        with self._conectar() as conexao:
            conexao.execute("BEGIN IMMEDIATE")
            partida = self._buscar(conexao, partida_id)

            if partida["status"] != "em_andamento":
                raise ValueError("A partida não está em andamento.")

            tabuleiro, jogadas = self._reconstruir(conexao, partida_id)
            esperado = (
                Tabuleiro.JOGADOR_X
                if len(jogadas) % 2 == 0
                else Tabuleiro.JOGADOR_O
            )

            if jogador != esperado:
                raise ValueError("Não é a vez desse jogador.")

            tabuleiro.jogar(coluna, jogador)

            conexao.execute(
                "INSERT INTO jogadas VALUES (?, ?, ?, ?, ?, ?)",
                (
                    partida_id,
                    len(jogadas) + 1,
                    jogador,
                    coluna,
                    None if metricas is None
                    else json.dumps(metricas, ensure_ascii=False),
                    agora(),
                ),
            )

            if tabuleiro.terminou():
                conexao.execute(
                    "UPDATE partidas SET finalizada_em = ?, vencedor = ?, "
                    "status = 'finalizada' WHERE id = ?",
                    (agora(), tabuleiro.vencedor(), partida_id),
                )

            return tabuleiro

    def abandonar_partida(self, partida_id):
        with self._conectar() as conexao:
            self._buscar(conexao, partida_id)
            conexao.execute( 
                "UPDATE partidas SET finalizada_em = ?, "
                "status = 'abandonada' "
                "WHERE id = ? AND status = 'em_andamento'",
                (agora(), partida_id),
            )

    def listar_partidas(self):
        with self._conectar() as conexao:
            linhas = conexao.execute(
                "SELECT p.*, COUNT(j.ordem) AS total_jogadas "
                "FROM partidas p "
                "LEFT JOIN jogadas j ON j.partida_id = p.id "
                "GROUP BY p.id ORDER BY p.id DESC"
            ).fetchall()

        return [self._formatar(linha) for linha in linhas]

    def obter_partida(self, partida_id):
        with self._conectar() as conexao:
            partida = self._formatar(self._buscar(conexao, partida_id))
            tabuleiro, jogadas = self._reconstruir(conexao, partida_id)

        partida["total_jogadas"] = len(jogadas)
        partida["jogadas"] = jogadas
        partida["tabuleiro"] = tabuleiro.tabuleiro
        return partida

    def exportar_json(self, destino):
        partidas = [
            self.obter_partida(partida["id"])
            for partida in reversed(self.listar_partidas())
        ]
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)

        with open(destino, "w", encoding="utf-8") as arquivo:
            json.dump(partidas, arquivo, ensure_ascii=False, indent=4)

        return destino

    def exportar_csv(self, destino):
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)

        with open(destino, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo)
            escritor.writerow([
                "partida_id", "status", "vencedor", "configuracao",
                "ordem", "jogador", "coluna", "metricas",
            ])

            for resumo in reversed(self.listar_partidas()):
                partida = self.obter_partida(resumo["id"])

                for jogada in partida["jogadas"]:
                    escritor.writerow([
                        partida["id"],
                        partida["status"],
                        partida["vencedor"],
                        json.dumps(
                            partida["configuracao"], ensure_ascii=False
                        ),
                        jogada["ordem"],
                        jogada["jogador"],
                        jogada["coluna"],
                        json.dumps(jogada["metricas"], ensure_ascii=False),
                    ])

        return destino

    def registrar_analise(self, entrada, resultados):
        with self._conectar() as conexao:
            cursor = conexao.execute(
                "INSERT INTO analises (executada_em, entrada, resultados) "
                "VALUES (?, ?, ?)",
                (
                    agora(),
                    json.dumps(entrada, ensure_ascii=False),
                    json.dumps(resultados, ensure_ascii=False),
                ),
            )
            return cursor.lastrowid

    def listar_analises(self):
        with self._conectar() as conexao:
            linhas = conexao.execute(
                "SELECT * FROM analises ORDER BY id DESC"
            ).fetchall()

        return [
            {
                "id": linha["id"],
                "executada_em": linha["executada_em"],
                "entrada": json.loads(linha["entrada"]),
                "resultados": json.loads(linha["resultados"]),
            }
            for linha in linhas
        ]

    def _buscar(self, conexao, partida_id):
        linha = conexao.execute(
            "SELECT * FROM partidas WHERE id = ?", (partida_id,)
        ).fetchone()

        if linha is None:
            raise ValueError("Partida não encontrada.")

        return linha

    def _reconstruir(self, conexao, partida_id):
        linhas = conexao.execute(
            "SELECT ordem, jogador, coluna, metricas, registrada_em "
            "FROM jogadas WHERE partida_id = ? ORDER BY ordem",
            (partida_id,),
        ).fetchall()

        configuracao = json.loads(
            self._buscar(conexao, partida_id)["configuracao"]
        )
        tabuleiro = Tabuleiro(configuracao.get("tabuleiro_inicial"))
        jogadas = []

        for linha in linhas:
            jogada = dict(linha)

            if jogada["metricas"] is not None:
                jogada["metricas"] = json.loads(jogada["metricas"])

            tabuleiro.jogar(jogada["coluna"], jogada["jogador"])
            jogadas.append(jogada)

        return tabuleiro, jogadas

    def _formatar(self, linha):
        partida = dict(linha)
        partida["configuracao"] = json.loads(partida["configuracao"])
        return partida