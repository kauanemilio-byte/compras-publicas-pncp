"""Baixa contratacoes publicadas no PNCP e salva um CSV.

Uso:
  python coleta.py 20260803 20260803
  python coleta.py 20260803 20260803 6
  python coleta.py 20260801 20260831 --uf AC
"""

from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
MODALIDADES = [1, 4, 6, 8, 9, 12]
# So estes objetos aninhados viram colunas. Lista ou dict restante vai como JSON.
ANINHADOS = {
    "orgaoEntidade": ["cnpj", "razaoSocial", "poderId", "esferaId"],
    "unidadeOrgao": ["ufSigla", "municipioNome", "codigoUnidade", "nomeUnidade"],
    "amparoLegal": ["codigo", "nome"],
}
# Nome de usuario do sistema de origem nao entra na analise.
OMITIR = {"usuarioNome"}
# A API devolve 429 sem Retry-After. A pausa entre paginas e o backoff no 429
# existem para nao martelar o servico.
PAUSA = 1.0
USER_AGENT = "compras-publicas-pncp/1.0 (estudo com dados publicos)"


def validar_data(valor: str) -> str:
    if len(valor) == 8 and valor.isdigit():
        return valor
    raise argparse.ArgumentTypeError("use AAAAMMDD")


def achatar(reg: dict) -> dict:
    linha = {}
    for chave, valor in reg.items():
        if chave in OMITIR:
            continue
        if chave in ANINHADOS:
            bloco = valor or {}
            for sub in ANINHADOS[chave]:
                linha[f"{chave}_{sub}"] = bloco.get(sub)
        elif isinstance(valor, (dict, list)):
            linha[chave] = json.dumps(valor, ensure_ascii=False)
        else:
            linha[chave] = valor
    return linha


def _get(params: dict, tentativas: int = 5) -> dict:
    url = f"{API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
    )
    for i in range(tentativas):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                corpo = resp.read()
                if resp.status == 204 or not corpo.strip():
                    return {"data": [], "totalPaginas": 0, "totalRegistros": 0}
                return json.loads(corpo.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 204:
                return {"data": [], "totalPaginas": 0, "totalRegistros": 0}
            if exc.code != 429 or i == tentativas - 1:
                raise
            espera = 5 * (i + 1)
            print(f"  429, aguardando {espera}s")
            time.sleep(espera)
        except Exception as exc:
            if i == tentativas - 1:
                raise
            print(f"  retry {i + 1}: {exc}")
            time.sleep(2 * (i + 1))
    raise RuntimeError("falha ao consultar o PNCP")


def coletar(
    inicio: str,
    fim: str,
    modalidade: int,
    uf: str | None = None,
    pagina_max: int | None = None,
    pausa: float = PAUSA,
) -> list[dict]:
    pagina = 1
    registros: list[dict] = []
    while True:
        params: dict = {
            "dataInicial": inicio,
            "dataFinal": fim,
            "codigoModalidadeContratacao": modalidade,
            "pagina": pagina,
            "tamanhoPagina": 50,
        }
        if uf:
            params["uf"] = uf
        pagina_api = _get(params)
        time.sleep(pausa)
        registros.extend(achatar(item) for item in pagina_api.get("data") or [])
        total = pagina_api.get("totalPaginas") or 0
        print(f"  modalidade {modalidade}: pagina {pagina}/{total} ({len(registros)} regs)")
        if pagina >= total or (pagina_max is not None and pagina >= pagina_max):
            return registros
        pagina += 1


def salvar(linhas: list[dict], destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    campos = sorted({chave for linha in linhas for chave in linha})
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=campos)
        writer.writeheader()
        writer.writerows(linhas)


def destino_padrao(inicio: str, fim: str, uf: str | None) -> Path:
    sufixo = f"_{uf}" if uf else ""
    return Path("dados") / f"contratacoes_{inicio}_{fim}{sufixo}.csv"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Baixa contratacoes publicadas no PNCP.")
    parser.add_argument("inicio", type=validar_data, help="data inicial AAAAMMDD")
    parser.add_argument("fim", type=validar_data, help="data final AAAAMMDD")
    parser.add_argument(
        "modalidade", nargs="?", type=int, help="codigo da modalidade; padrao: todas"
    )
    parser.add_argument("--uf", help="sigla da UF (2 letras) para uma janela menor")
    parser.add_argument("--max-paginas", type=int, help="teto de paginas por modalidade")
    parser.add_argument("--saida", type=Path, help="caminho do CSV")
    args = parser.parse_args(argv)

    if args.modalidade is not None and args.modalidade not in MODALIDADES:
        raise SystemExit(f"modalidade desconhecida: {args.modalidade} (use {MODALIDADES})")
    uf = args.uf.upper() if args.uf else None
    if uf is not None and (len(uf) != 2 or not uf.isalpha()):
        raise SystemExit("uf invalida: use a sigla com 2 letras, por exemplo AC")

    modalidades = [args.modalidade] if args.modalidade else MODALIDADES
    linhas: list[dict] = []
    for modalidade in modalidades:
        linhas.extend(
            coletar(
                args.inicio,
                args.fim,
                modalidade,
                uf=uf,
                pagina_max=args.max_paginas,
            )
        )
    if not linhas:
        print("nada encontrado")
        return
    saida = args.saida or destino_padrao(args.inicio, args.fim, uf)
    salvar(linhas, saida)
    print(f"\n{len(linhas)} contratacoes -> {saida}")


if __name__ == "__main__":
    main()
