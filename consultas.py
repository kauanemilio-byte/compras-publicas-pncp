"""Roda as consultas de sql/ e salva o grafico de modalidades.

Uso:
  python consultas.py
  python consultas.py dados/pncp.db --grafico docs/modalidades.png
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SQL_DIR = RAIZ / "sql"


def fmt(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, float):
        if valor == 0:
            return "0"
        return f"{valor:.0f}" if valor.is_integer() else f"{valor:.1f}"
    return str(valor)


def enunciado(sql: str) -> str:
    for linha in sql.splitlines():
        texto = linha.strip()
        if texto.startswith("--") and not texto.startswith("-- Exemplo"):
            return texto.lstrip("-").strip()
    return ""


def imprimir(colunas: list[str], linhas: list) -> None:
    tabela = [[fmt(valor) for valor in linha] for linha in linhas]
    larguras = [len(coluna) for coluna in colunas]
    for linha in tabela:
        for i, celula in enumerate(linha):
            larguras[i] = max(larguras[i], len(celula))
    print("  ".join(coluna.ljust(larguras[i]) for i, coluna in enumerate(colunas)))
    print("  ".join("-" * largura for largura in larguras))
    for linha in tabela:
        print("  ".join(celula.ljust(larguras[i]) for i, celula in enumerate(linha)))


def gerar_grafico(rotulos: list[str], valores: list, destino: Path, titulo: str) -> None:
    import matplotlib

    if "matplotlib.pyplot" not in sys.modules:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pares = sorted(zip(rotulos, valores, strict=True), key=lambda par: par[1])
    nomes = [par[0] for par in pares]
    quantidades = [par[1] for par in pares]
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    barras = ax.barh(nomes, quantidades, color="#1f4e79")
    ax.bar_label(barras, padding=3)
    ax.set_xlabel("Quantidade de contratações")
    ax.set_title(titulo)
    fig.savefig(destino, dpi=120, bbox_inches="tight")
    plt.close(fig)


def rodar(db_path: Path, sql_dir: Path = SQL_DIR, grafico: Path | None = None) -> None:
    if not db_path.is_file():
        raise SystemExit(f"banco nao encontrado: {db_path}")
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        for caminho in sorted(sql_dir.glob("*.sql")):
            sql = caminho.read_text(encoding="utf-8")
            print(f"\n=== {caminho.name} ===")
            titulo = enunciado(sql)
            if titulo:
                print(titulo)
            cur = con.execute(sql)
            colunas = [item[0] for item in cur.description]
            imprimir(colunas, cur.fetchall())
        if grafico is None:
            return
        sql_modalidade = (sql_dir / "01_modalidade.sql").read_text(encoding="utf-8")
        linhas = con.execute(sql_modalidade).fetchall()
        inicio, fim, total = con.execute(
            """
            SELECT MIN(date(dataPublicacaoPncp)),
                   MAX(date(dataPublicacaoPncp)),
                   COUNT(*)
            FROM contratacoes
            """
        ).fetchone()
        if not total:
            print("\nsem registros, grafico nao gerado")
            return
        titulo = f"Contratações por modalidade ({total} registros, {inicio} a {fim})"
        gerar_grafico(
            [linha["modalidadeNome"] for linha in linhas],
            [linha["qtd"] for linha in linhas],
            grafico,
            titulo,
        )
        print(f"\ngrafico -> {grafico}")
    finally:
        con.close()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Roda as consultas SQL e gera o grafico.")
    parser.add_argument("banco", nargs="?", type=Path, default=Path("dados/pncp.db"))
    parser.add_argument("--grafico", type=Path, default=Path("docs/modalidades.png"))
    parser.add_argument("--sem-grafico", action="store_true")
    args = parser.parse_args(argv)
    rodar(args.banco, grafico=None if args.sem_grafico else args.grafico)


if __name__ == "__main__":
    main()
