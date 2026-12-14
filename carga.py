"""Carrega CSV do PNCP em SQLite: tabelas contratacoes e orgaos.

A chave da contratacao e numeroControlePNCP. O orgao entra pela chave publica
cnpj, e a contratacao aponta para ele (orgaoCnpj). Cada execucao recria o banco
a partir dos CSV informados.

Uso:
  python carga.py dados/contratacoes_20260803_20260803.csv
  python carga.py dados/a.csv dados/b.csv -o dados/pncp.db
"""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE orgaos (
    cnpj TEXT PRIMARY KEY,
    razaoSocial TEXT,
    esferaId TEXT,
    poderId TEXT
);

CREATE TABLE contratacoes (
    numeroControlePNCP TEXT PRIMARY KEY,
    orgaoCnpj TEXT REFERENCES orgaos(cnpj),
    modalidadeId INTEGER,
    modalidadeNome TEXT,
    uf TEXT,
    municipio TEXT,
    valorTotalEstimado REAL,
    valorTotalHomologado REAL,
    dataPublicacaoPncp TEXT,
    dataEncerramentoProposta TEXT,
    situacaoCompraNome TEXT,
    srp INTEGER,
    anoCompra INTEGER
);
"""

COLUNAS = {
    "numeroControlePNCP",
    "orgaoEntidade_cnpj",
    "orgaoEntidade_razaoSocial",
    "orgaoEntidade_esferaId",
    "orgaoEntidade_poderId",
    "modalidadeNome",
    "unidadeOrgao_ufSigla",
    "valorTotalEstimado",
    "dataPublicacaoPncp",
    "dataEncerramentoProposta",
    "situacaoCompraNome",
}


def como_num(valor) -> float | None:
    if valor is None or str(valor).strip() == "":
        return None
    return float(valor)


def como_int(valor) -> int | None:
    if valor is None or str(valor).strip() == "":
        return None
    return int(valor)


def como_bool(valor) -> int | None:
    if valor is None or str(valor).strip() == "":
        return None
    return 1 if str(valor).strip().lower() in {"1", "true", "t", "sim"} else 0


def carregar(csvs: list[Path], db_path: Path) -> tuple[int, int]:
    for caminho in csvs:
        if not caminho.is_file():
            raise SystemExit(f"arquivo nao encontrado: {caminho}")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    try:
        con.execute("PRAGMA foreign_keys = OFF")
        con.execute("DROP TABLE IF EXISTS contratacoes")
        con.execute("DROP TABLE IF EXISTS orgaos")
        con.executescript(SCHEMA)
        con.execute("PRAGMA foreign_keys = ON")
        for caminho in csvs:
            with caminho.open(newline="", encoding="utf-8") as arquivo:
                reader = csv.DictReader(arquivo)
                faltando = COLUNAS - set(reader.fieldnames or [])
                if faltando:
                    raise SystemExit(f"{caminho} sem colunas: {', '.join(sorted(faltando))}")
                for row in reader:
                    _inserir(con, row, caminho)
        totais = (
            con.execute("SELECT COUNT(*) FROM orgaos").fetchone()[0],
            con.execute("SELECT COUNT(*) FROM contratacoes").fetchone()[0],
        )
        con.commit()
        return totais
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def _inserir(con: sqlite3.Connection, row: dict, caminho: Path) -> None:
    controle = (row.get("numeroControlePNCP") or "").strip()
    if not controle:
        raise SystemExit(f"linha sem numeroControlePNCP em {caminho}")
    cnpj = (row.get("orgaoEntidade_cnpj") or "").strip() or None
    if cnpj:
        con.execute(
            """
            INSERT OR REPLACE INTO orgaos (cnpj, razaoSocial, esferaId, poderId)
            VALUES (?, ?, ?, ?)
            """,
            (
                cnpj,
                row.get("orgaoEntidade_razaoSocial"),
                row.get("orgaoEntidade_esferaId"),
                row.get("orgaoEntidade_poderId"),
            ),
        )
    con.execute(
        """
        INSERT OR REPLACE INTO contratacoes (
            numeroControlePNCP, orgaoCnpj, modalidadeId, modalidadeNome,
            uf, municipio, valorTotalEstimado, valorTotalHomologado,
            dataPublicacaoPncp, dataEncerramentoProposta,
            situacaoCompraNome, srp, anoCompra
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            controle,
            cnpj,
            como_int(row.get("modalidadeId")),
            row.get("modalidadeNome"),
            row.get("unidadeOrgao_ufSigla"),
            row.get("unidadeOrgao_municipioNome"),
            como_num(row.get("valorTotalEstimado")),
            como_num(row.get("valorTotalHomologado")),
            row.get("dataPublicacaoPncp") or None,
            row.get("dataEncerramentoProposta") or None,
            row.get("situacaoCompraNome"),
            como_bool(row.get("srp")),
            como_int(row.get("anoCompra")),
        ),
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Carrega CSV do PNCP em SQLite.")
    parser.add_argument("csvs", nargs="+", type=Path)
    parser.add_argument("-o", "--banco", type=Path, default=Path("dados/pncp.db"))
    args = parser.parse_args(argv)
    orgaos, contratacoes = carregar(args.csvs, args.banco)
    print(f"{contratacoes} contratacoes, {orgaos} orgaos -> {args.banco}")


if __name__ == "__main__":
    main()
