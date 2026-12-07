import json
import random
from pathlib import Path

from src.data.dataset import (
    carregar_base,
    carregar_posicoes_selecionadas,
)


PASTA_DADOS = Path(__file__).resolve().parent.parent / "data"


def registrar_indices():
    registros = carregar_base(PASTA_DADOS / "connect-4.data")
    salvas = carregar_posicoes_selecionadas(
        PASTA_DADOS / "posicoes_selecionadas.json"
    )
    indices = random.Random(42).sample(range(len(registros)), len(salvas))

    for indice, salva in zip(indices, salvas):
        if registros[indice]["tabuleiro"].tabuleiro != salva["tabuleiro"].tabuleiro:
            raise ValueError("Os índices não correspondem às posições salvas.")

    dados = {
        "semente": 42,
        "base_do_indice": 0,
        "posicoes": [
            {"posicao": numero, "indice": indice}
            for numero, indice in enumerate(indices, start=1)
        ],
    }
    destino = PASTA_DADOS / "indices_selecionados.json"
    destino.write_text(json.dumps(dados, indent=4), encoding="utf-8")

    print(f"Índices: {indices}")
    print(f"Salvos em: {destino}")


if __name__ == "__main__":
    registrar_indices()