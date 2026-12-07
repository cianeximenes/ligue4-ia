
import hashlib
import json
from pathlib import Path

from src.data.dataset import (
    carregar_base,
    selecionar_posicoes,
    validar_tabuleiro_dataset,
)


# Localização dos arquivos
PASTA_PROJETO = Path(__file__).resolve().parent.parent
CAMINHO_BASE = PASTA_PROJETO / "data" / "connect-4.data"
CAMINHO_SAIDA = PASTA_PROJETO / "data" / "posicoes_selecionadas.json"

# Configurações da seleção
QUANTIDADE_POSICOES = 20
SEMENTE = 42


def calcular_sha256(caminho):
    """Calcula o hash SHA-256 de um arquivo."""

    hash_arquivo = hashlib.sha256()

    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(4096), b""):
            hash_arquivo.update(bloco)

    return hash_arquivo.hexdigest()


def salvar_posicoes(posicoes, hash_base):
    """Salva as posições selecionadas em formato JSON."""

    dados = {
        "base_original": "UCI Connect-4",
        "quantidade": len(posicoes),
        "semente": SEMENTE,
        "sha256_base": hash_base,
        "posicoes": [],
    }

    for numero, registro in enumerate(posicoes, start=1):
        tabuleiro = registro["tabuleiro"]

        dados["posicoes"].append({
            "id": numero,
            "tabuleiro": tabuleiro.tabuleiro,
            "resultado": registro["resultado"],
            "proximo_jogador": registro["proximo_jogador"],
        })

    with open(CAMINHO_SAIDA, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)


def preparar_dataset():
    """Executa o processamento completo da base de dados."""

    if not CAMINHO_BASE.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {CAMINHO_BASE}"
        )

    print("Calculando SHA-256...")
    hash_base = calcular_sha256(CAMINHO_BASE)

    print("Carregando base de dados...")
    registros = carregar_base(CAMINHO_BASE)

    print(f"Registros carregados: {len(registros)}")

    print("Selecionando posições...")
    posicoes = selecionar_posicoes(
        registros,
        quantidade=QUANTIDADE_POSICOES,
        semente=SEMENTE,
    )

    for registro in posicoes:
        validar_tabuleiro_dataset(registro["tabuleiro"])

    salvar_posicoes(posicoes, hash_base)

    print("\nPreparação concluída!")
    print(f"Posições selecionadas: {len(posicoes)}")
    print(f"Semente utilizada: {SEMENTE}")
    print(f"SHA-256: {hash_base}")
    print(f"Arquivo gerado: {CAMINHO_SAIDA}")


if __name__ == "__main__":
    preparar_dataset()
