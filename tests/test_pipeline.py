"""Amostra gerada aqui: esquema da carga, consultas e grafico. Sem rede e sem CSV baixado."""

import csv
import io
import sqlite3
import urllib.error
from pathlib import Path

import pytest

import carga
import coleta
import consultas

RAIZ = Path(__file__).resolve().parents[1]
SQL = RAIZ / "sql"

CAMPOS = [
    "numeroControlePNCP",
    "valorTotalEstimado",
    "valorTotalHomologado",
    "dataPublicacaoPncp",
    "dataEncerramentoProposta",
    "modalidadeId",
    "modalidadeNome",
    "orgaoEntidade_cnpj",
    "orgaoEntidade_razaoSocial",
    "orgaoEntidade_esferaId",
    "orgaoEntidade_poderId",
    "unidadeOrgao_ufSigla",
    "unidadeOrgao_municipioNome",
    "situacaoCompraNome",
    "srp",
    "anoCompra",
]


def _linha(**kwargs):
    base = {campo: "" for campo in CAMPOS}
    base.update(kwargs)
    return base


def escrever_amostra(caminho: Path) -> None:
    linhas = [
        _linha(
            numeroControlePNCP="A-100",
            valorTotalEstimado="100",
            dataPublicacaoPncp="2026-08-03T00:00:00",
            dataEncerramentoProposta="2026-08-13T00:00:00",
            modalidadeId="6",
            modalidadeNome="Pregão - Eletrônico",
            orgaoEntidade_cnpj="11111111000191",
            orgaoEntidade_razaoSocial="ORGAO A",
            orgaoEntidade_esferaId="M",
            orgaoEntidade_poderId="E",
            unidadeOrgao_ufSigla="AC",
            unidadeOrgao_municipioNome="Rio Branco",
            situacaoCompraNome="Divulgada no PNCP",
            srp="False",
            anoCompra="2026",
        ),
        _linha(
            numeroControlePNCP="A-300",
            valorTotalEstimado="300",
            dataPublicacaoPncp="2026-08-03T00:00:00",
            dataEncerramentoProposta="2026-08-11T00:00:00",
            modalidadeId="6",
            modalidadeNome="Pregão - Eletrônico",
            orgaoEntidade_cnpj="11111111000191",
            orgaoEntidade_razaoSocial="ORGAO A",
            orgaoEntidade_esferaId="M",
            orgaoEntidade_poderId="E",
            unidadeOrgao_ufSigla="AC",
            situacaoCompraNome="Divulgada no PNCP",
            srp="False",
            anoCompra="2026",
        ),
        _linha(
            numeroControlePNCP="B-900",
            valorTotalEstimado="900",
            valorTotalHomologado="800",
            dataPublicacaoPncp="2026-08-03T00:00:00",
            dataEncerramentoProposta="2026-08-06T00:00:00",
            modalidadeId="8",
            modalidadeNome="Dispensa",
            orgaoEntidade_cnpj="22222222000191",
            orgaoEntidade_razaoSocial="ORGAO B",
            orgaoEntidade_esferaId="F",
            orgaoEntidade_poderId="E",
            unidadeOrgao_ufSigla="DF",
            situacaoCompraNome="Homologada",
            srp="True",
            anoCompra="2026",
        ),
        _linha(
            numeroControlePNCP="B-50",
            valorTotalEstimado="50",
            dataPublicacaoPncp="2026-08-03T00:00:00",
            dataEncerramentoProposta="2026-08-05T00:00:00",
            modalidadeId="8",
            modalidadeNome="Dispensa",
            orgaoEntidade_cnpj="22222222000191",
            orgaoEntidade_razaoSocial="ORGAO B",
            orgaoEntidade_esferaId="F",
            orgaoEntidade_poderId="E",
            unidadeOrgao_ufSigla="DF",
            situacaoCompraNome="Divulgada no PNCP",
            srp="False",
            anoCompra="2026",
        ),
        _linha(
            numeroControlePNCP="C-10",
            valorTotalEstimado="10",
            dataPublicacaoPncp="2026-08-03T00:00:00",
            dataEncerramentoProposta="2026-08-23T00:00:00",
            modalidadeId="9",
            modalidadeNome="Inexigibilidade",
            orgaoEntidade_cnpj="33333333000191",
            orgaoEntidade_razaoSocial="ORGAO C",
            orgaoEntidade_esferaId="E",
            orgaoEntidade_poderId="E",
            unidadeOrgao_ufSigla="SP",
            situacaoCompraNome="Anulada",
            srp="False",
            anoCompra="2026",
        ),
        _linha(
            numeroControlePNCP="B-vazio",
            dataPublicacaoPncp="2026-08-03T00:00:00",
            dataEncerramentoProposta="2026-08-07T00:00:00",
            modalidadeId="8",
            modalidadeNome="Dispensa",
            orgaoEntidade_cnpj="22222222000191",
            orgaoEntidade_razaoSocial="ORGAO B",
            orgaoEntidade_esferaId="F",
            orgaoEntidade_poderId="E",
            unidadeOrgao_ufSigla="DF",
            situacaoCompraNome="Divulgada no PNCP",
            srp="False",
            anoCompra="2026",
        ),
    ]
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=CAMPOS)
        writer.writeheader()
        writer.writerows(linhas)


def _consultar(db: Path, nome: str):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    try:
        return con.execute((SQL / nome).read_text(encoding="utf-8")).fetchall()
    finally:
        con.close()


def test_achatar_omite_usuario_e_abre_orgao():
    linha = coleta.achatar(
        {
            "numeroControlePNCP": "X",
            "usuarioNome": "nao-gravar",
            "orgaoEntidade": {
                "cnpj": "1",
                "razaoSocial": "A",
                "poderId": "E",
                "esferaId": "M",
            },
            "fontesOrcamentarias": [{"codigo": 1}],
        }
    )
    assert "usuarioNome" not in linha
    assert linha["orgaoEntidade_cnpj"] == "1"
    assert linha["orgaoEntidade_esferaId"] == "M"
    assert linha["fontesOrcamentarias"].startswith("[")


def test_resposta_204_vira_lista_vazia(monkeypatch):
    class Resp:
        status = 204

        def read(self):
            return b""

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(coleta.urllib.request, "urlopen", lambda *args, **kwargs: Resp())
    assert coleta._get({"pagina": 1})["data"] == []


def test_retenta_depois_de_429(monkeypatch):
    chamadas = {"n": 0}

    class Ok:
        status = 200

        def read(self):
            return b'{"data":[],"totalPaginas":0,"totalRegistros":0}'

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def fake(*args, **kwargs):
        chamadas["n"] += 1
        if chamadas["n"] == 1:
            raise urllib.error.HTTPError(
                "https://pncp.gov.br",
                429,
                "limite",
                None,
                io.BytesIO(b""),
            )
        return Ok()

    monkeypatch.setattr(coleta.urllib.request, "urlopen", fake)
    monkeypatch.setattr(coleta.time, "sleep", lambda _s: None)
    saida = coleta._get({"pagina": 1})
    assert saida["totalPaginas"] == 0
    assert chamadas["n"] == 2


def test_erro_http_que_nao_e_limite_sobe(monkeypatch):
    def fake(*args, **kwargs):
        raise urllib.error.HTTPError(
            "https://pncp.gov.br",
            500,
            "erro",
            None,
            io.BytesIO(b""),
        )

    monkeypatch.setattr(coleta.urllib.request, "urlopen", fake)
    with pytest.raises(urllib.error.HTTPError):
        coleta._get({"pagina": 1})


def test_coleta_para_no_maximo_de_paginas(monkeypatch):
    vistas = []

    def fake(params, tentativas=5):
        vistas.append(dict(params))
        return {
            "data": [{"numeroControlePNCP": str(params["pagina"]), "modalidadeNome": "Dispensa"}],
            "totalPaginas": 5,
        }

    monkeypatch.setattr(coleta, "_get", fake)
    monkeypatch.setattr(coleta.time, "sleep", lambda _s: None)
    regs = coleta.coletar("20260803", "20260803", 8, uf="ac", pagina_max=2, pausa=0)
    assert [item["pagina"] for item in vistas] == [1, 2]
    assert vistas[0]["uf"] == "ac"
    assert [item["numeroControlePNCP"] for item in regs] == ["1", "2"]


def test_cada_consulta_tem_pergunta():
    arquivos = sorted(SQL.glob("*.sql"))
    assert len(arquivos) == 9
    for caminho in arquivos:
        primeira = caminho.read_text(encoding="utf-8").splitlines()[0]
        assert primeira.startswith("-- ")
        assert consultas.enunciado(caminho.read_text(encoding="utf-8"))


def test_carga_esquema_e_consultas(tmp_path):
    csv_path = tmp_path / "amostra.csv"
    db_path = tmp_path / "pncp.db"
    escrever_amostra(csv_path)
    orgaos, contratacoes = carga.carregar([csv_path], db_path)
    assert (orgaos, contratacoes) == (3, 6)

    con = sqlite3.connect(db_path)
    info = list(con.execute("PRAGMA table_info(contratacoes)"))
    assert [row[1] for row in info if row[5] == 1] == ["numeroControlePNCP"]
    info_orgao = list(con.execute("PRAGMA table_info(orgaos)"))
    assert [row[1] for row in info_orgao if row[5] == 1] == ["cnpj"]
    homologado = con.execute(
        "SELECT valorTotalHomologado, srp FROM contratacoes WHERE numeroControlePNCP = 'B-900'"
    ).fetchone()
    assert homologado == (800.0, 1)
    vazio = con.execute(
        "SELECT valorTotalEstimado FROM contratacoes WHERE numeroControlePNCP = 'B-vazio'"
    ).fetchone()
    assert vazio[0] is None
    con.close()

    modalidades = _consultar(db_path, "01_modalidade.sql")
    assert [
        (r["modalidadeNome"], r["qtd"], r["valor_estimado"], r["ticket_mediano"])
        for r in modalidades
    ] == [
        ("Dispensa", 3, 950, 475),
        ("Pregão - Eletrônico", 2, 400, 200),
        ("Inexigibilidade", 1, 10, 10),
    ]

    esferas = _consultar(db_path, "02_esfera_poder.sql")
    assert [(r["esferaId"], r["poderId"], r["qtd"]) for r in esferas] == [
        ("F", "E", 3),
        ("M", "E", 2),
        ("E", "E", 1),
    ]

    ufs = _consultar(db_path, "03_uf.sql")
    assert [(r["uf"], r["qtd"]) for r in ufs] == [("DF", 3), ("AC", 2), ("SP", 1)]

    orgaos_valor = _consultar(db_path, "04_orgaos_valor.sql")
    assert [r["razaoSocial"] for r in orgaos_valor] == ["ORGAO B", "ORGAO A", "ORGAO C"]
    assert orgaos_valor[0]["valor_estimado"] == 950

    concentracao = _consultar(db_path, "05_concentracao.sql")[0]
    assert concentracao["certames_com_valor"] == 5
    assert concentracao["certames_no_topo"] == 1
    assert concentracao["pct_valor"] == pytest.approx(66.2)

    prazos = _consultar(db_path, "06_prazo.sql")
    assert [(r["modalidadeNome"], r["mediana_dias"]) for r in prazos] == [
        ("Dispensa", 3),
        ("Pregão - Eletrônico", 9),
        ("Inexigibilidade", 20),
    ]

    situacao = _consultar(db_path, "07_situacao.sql")
    assert [(r["situacaoCompraNome"], r["qtd"]) for r in situacao] == [
        ("Divulgada no PNCP", 4),
        ("Anulada", 1),
        ("Homologada", 1),
    ]

    ranking = _consultar(db_path, "08_ranking_uf.sql")
    assert [(r["uf"], r["razaoSocial"], r["posicao_na_uf"]) for r in ranking] == [
        ("DF", "ORGAO B", 1),
        ("AC", "ORGAO A", 1),
        ("SP", "ORGAO C", 1),
    ]

    participacao = _consultar(db_path, "09_participacao_modalidade.sql")
    assert [(r["modalidadeNome"], r["pct_valor"]) for r in participacao] == [
        ("Dispensa", pytest.approx(69.9)),
        ("Pregão - Eletrônico", pytest.approx(29.4)),
        ("Inexigibilidade", pytest.approx(0.7)),
    ]


def test_carga_recria_o_banco(tmp_path):
    completo = tmp_path / "completo.csv"
    curto = tmp_path / "curto.csv"
    db_path = tmp_path / "pncp.db"
    escrever_amostra(completo)
    with completo.open(encoding="utf-8") as arquivo:
        linhas = arquivo.readlines()
    curto.write_text(linhas[0] + linhas[1], encoding="utf-8")
    carga.carregar([completo], db_path)
    _, n = carga.carregar([curto], db_path)
    assert n == 1


def test_csv_sem_coluna_obrigatoria(tmp_path):
    caminho = tmp_path / "ruim.csv"
    caminho.write_text("numeroControlePNCP\nX\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        carga.carregar([caminho], tmp_path / "pncp.db")


def test_grafico_png(tmp_path):
    csv_path = tmp_path / "amostra.csv"
    db_path = tmp_path / "pncp.db"
    png = tmp_path / "docs" / "modalidades.png"
    escrever_amostra(csv_path)
    carga.carregar([csv_path], db_path)
    consultas.rodar(db_path, grafico=png)
    assert png.read_bytes().startswith(b"\x89PNG")
