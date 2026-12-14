# Compras públicas: pipeline de dados do PNCP

Kauan Emilio Castilho Pessanha, estudante de Economia e estagiário em planejamento logístico.

Pipeline em Python e SQL que coleta contratações públicas da API aberta do **PNCP** (Portal Nacional de Contratações Públicas, obrigatório desde a Lei 14.133/2021), carrega um banco SQLite e responde perguntas sobre como o governo compra.

Razão social e CNPJ abaixo são dados abertos de órgãos públicos, como a API os publica.

## O que responde

1. Como se compra: distribuição por modalidade (pregão, dispensa, inexigibilidade e as outras da coleta)
2. Quem compra: esfera e poder do órgão
3. Onde: concentração por UF
4. Quais órgãos concentram valor estimado
5. Concentração: participação do 1% maior de certames
6. Prazo para propostas, por modalidade
7. Situação dos certames

As consultas 2, 4 e 8 usam `JOIN`. A 8 usa CTE. As consultas 5, 6, 8 e 9 usam função de janela.

## Arquitetura

```mermaid
flowchart LR
  api[API publica do PNCP] --> coleta[coleta.py]
  coleta --> csv[CSV em dados/]
  csv --> carga[carga.py]
  carga --> db[(SQLite)]
  db --> sql[sql/*.sql]
  sql --> consultas[consultas.py]
  consultas --> grafico[docs/modalidades.png]
```

O banco é SQLite, da biblioteca padrão do Python. As consultas usam `JOIN`, CTE e janela, que o SQLite 3.45 deste projeto já executa.

## Como rodar

Python 3.12. A coleta usa só a biblioteca padrão. Pandas não entra: a análise está no SQL.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

python coleta.py 20260803 20260803 \
  && python carga.py dados/contratacoes_20260803_20260803.csv \
  && python consultas.py
```

Atalhos da coleta:

```bash
python coleta.py 20260803 20260803 6          # só pregão eletrônico
python coleta.py 20260801 20260831 --uf AC    # um estado, período maior
python -m pytest -q                            # não chama a API
```

O CSV e o `*.db` ficam em `dados/`, fora do Git. Cada `carga.py` recria o banco a partir dos CSV que você passar.

`consultas.py` imprime as nove consultas e grava o gráfico em `docs/modalidades.png`.

## Consultas SQL

Cada arquivo em `sql/` traz a pergunta, a consulta e o resultado na amostra sintética dos testes.

| Arquivo | Pergunta |
|---|---|
| `sql/01_modalidade.sql` | Quantidade, valor estimado e mediana por modalidade |
| `sql/02_esfera_poder.sql` | Quantidade e valor por esfera e poder (`JOIN`) |
| `sql/03_uf.sql` | Quantidade e valor por UF |
| `sql/04_orgaos_valor.sql` | Órgãos que concentram valor (`JOIN`) |
| `sql/05_concentracao.sql` | Fatia do valor no 1% maior de certames |
| `sql/06_prazo.sql` | Mediana dos dias entre publicação e encerramento |
| `sql/07_situacao.sql` | Situação dos certames |
| `sql/08_ranking_uf.sql` | Órgão líder de valor em cada UF (CTE e `RANK`) |
| `sql/09_participacao_modalidade.sql` | Participação da modalidade no valor (`SUM() OVER`) |

O 1% da consulta 5 é `n / 100` certames, com piso de 1 quando há menos de 100. É a mesma regra de uma divisão inteira.

## Resultados

Extração em **14/12/2026**. Janela: contratações **publicadas em 03/08/2026** (segunda-feira), Brasil, modalidades 1, 4, 6, 8, 9 e 12. A API devolveu **4.936 contratações** e **2.326 órgãos**. Publicação das 00:00 às 23:56 desse dia. Valor estimado total: **R$ 7.947.552.477,84**.

Os números abaixo são a saída das consultas, com separador de milhar. O script imprime o ponto decimal do SQLite.

### 1. Modalidade

| Modalidade | Qtd | Valor estimado (R$) | Mediana (R$) |
|---|---:|---:|---:|
| Dispensa | 2.240 | 473.204.516,7 | 5.580 |
| Pregão - Eletrônico | 1.500 | 4.273.683.711,2 | 262.061,4 |
| Inexigibilidade | 851 | 1.487.130.535,5 | 16.455,4 |
| Concorrência - Eletrônica | 247 | 1.594.518.627,6 | 729.009,9 |
| Credenciamento | 88 | 114.038.574,6 | 228.082,8 |
| Leilão - Eletrônico | 10 | 4.976.512,2 | 335.175 |

A dispensa é a mais numerosa e tem o menor ticket. O pregão leva 53,8% do valor estimado.

![Contratações por modalidade em 03/08/2026](docs/modalidades.png)

### 2. Esfera e poder

| Esfera | Poder | Qtd | Valor estimado (R$) |
|---|---|---:|---:|
| M | N | 2.787 | 1.906.958.605,5 |
| E | E | 668 | 1.136.556.087,5 |
| M | E | 531 | 269.944.300,9 |
| F | E | 366 | 3.171.252.693,2 |
| M | L | 217 | 15.501.255,0 |
| E | N | 126 | 339.120.098,0 |
| N | N | 84 | 250.364.233,4 |
| N | E | 60 | 654.505.699,1 |
| F | J | 38 | 62.439.486,3 |
| E | L | 31 | 318.067,0 |
| E | J | 22 | 58.899.268,6 |
| D | E | 3 | 81.616.812,4 |
| F | L | 3 | 75.871 |

Municípios (esfera M) são 3.535 certames, 71,6% da contagem. O executivo federal (F/E) são 366 certames e cerca de 40% do valor estimado.

### 3. UF

As 10 UFs com mais certames:

| UF | Qtd | Valor estimado (R$) |
|---|---:|---:|
| SP | 1.054 | 1.449.108.334,5 |
| RS | 611 | 211.312.101,9 |
| MG | 472 | 386.711.067,7 |
| SC | 359 | 246.780.988,9 |
| BA | 352 | 667.950.498,3 |
| PR | 343 | 630.042.502,1 |
| GO | 278 | 731.855.261,1 |
| RJ | 197 | 331.000.101,1 |
| CE | 172 | 102.761.794,5 |
| PE | 158 | 133.810.763,3 |

A UF é a da unidade compradora na API. Um órgão federal com unidade no DF aparece no DF, mesmo sendo da esfera federal.

### 4. Órgãos por valor estimado

| Órgão | CNPJ | Esfera | Qtd | Valor estimado (R$) |
|---|---|---|---:|---:|
| Comando do Exército | 00.394.452/0001-03 | F | 100 | 1.364.451.351,7 |
| IFSP | 10.882.594/0001-65 | F | 5 | 1.114.653.830,6 |
| Consórcio Intermunicipal Brasil Central/GO | 18.443.577/0001-33 | N | 1 | 492.308.639,6 |
| Ministério da Saúde | 00.394.544/0001-85 | F | 8 | 430.720.998,5 |
| Estado da Bahia | 13.937.032/0001-60 | E | 19 | 184.939.245,5 |
| Município de São Jerônimo da Serra | 76.290.683/0001-20 | M | 2 | 167.017.642,6 |
| Secretaria de Saneamento, Habitação e Desenvolvimento Urbano (ES) | 08.673.715/0001-17 | E | 2 | 166.402.792,1 |
| Bahia Secretaria da Administração | 13.323.274/0001-63 | E | 5 | 165.148.519,0 |
| Caixa Econômica Federal | 00.360.305/0001-04 | N | 5 | 132.425.803,9 |
| Secretaria da Educação (BA) | 13.937.065/0001-00 | E | 9 | 126.305.149,3 |

Os nomes saíram em maiúsculas, como na API. O IFSP está abreviado aqui; na base é Instituto Federal de Educação, Ciência e Tecnologia de São Paulo.

### 5. Concentração

Dos 4.936 certames com valor, os **49 maiores** (1%) reúnem **70,4%** do valor estimado. Um dia só já mostra cauda pesada; isso descreve 03/08/2026, não o ano.

### 6. Prazo de propostas

Mediana, em dias, só nas linhas em que publicação e encerramento vieram preenchidos.

| Modalidade | Mediana (dias) | Linhas com as duas datas |
|---|---:|---:|
| Inexigibilidade | 0 | 1 de 851 |
| Dispensa | 3,7 | 833 de 2.240 |
| Pregão - Eletrônico | 14,5 | 1.499 de 1.500 |
| Concorrência - Eletrônica | 15,9 | 247 de 247 |
| Credenciamento | 21 | 85 de 88 |
| Leilão - Eletrônico | 23 | 10 de 10 |

O pregão, a concorrência e o leilão têm data de encerramento quase sempre. A inexigibilidade deste dia tem um único par de datas, e o encerramento cai cerca de 0,04 dia antes da publicação: a mediana impressa (0) não serve para comparar com o pregão. Há 327 intervalos negativos no arquivo inteiro.

### 7. Situação

| Situação | Qtd |
|---|---:|
| Divulgada no PNCP | 4.842 |
| Revogada | 50 |
| Suspensa | 23 |
| Anulada | 21 |

### 8 e 9. Líder por UF e participação no valor

A consulta 8 lista o órgão de maior valor estimado em cada UF. Os cinco primeiros por valor, nesta janela:

| UF | Órgão líder | Valor (R$ milhões) |
|---|---|---:|
| DF | Comando do Exército | 1.280,9 |
| SP | IFSP | 1.114,7 |
| GO | Consórcio Intermunicipal Brasil Central/GO | 492,3 |
| BA | Estado da Bahia | 184,9 |
| PR | Município de São Jerônimo da Serra | 167,0 |

Participação no valor estimado (consulta 9): pregão 53,8%; concorrência 20,1%; inexigibilidade 18,7%; dispensa 6,0%; credenciamento 1,4%; leilão 0,1%. A soma passa de 100 por causa do arredondamento de uma casa.

## Dados e limites

- Fonte: `https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao`, sem chave. Entre páginas há pausa de 1 segundo; em HTTP 429 ou falha de rede o coletor espera e tenta de novo.
- Modalidades coletadas: 1 leilão eletrônico, 4 concorrência eletrônica, 6 pregão eletrônico, 8 dispensa, 9 inexigibilidade, 12 credenciamento.
- No pregão deste dia, a soma por UF fechou em 1.500, o mesmo total nacional da API. A janela usada aqui é o dia inteiro, nas seis modalidades.
- `valorTotalEstimado` é o valor do edital. `valorTotalHomologado` é o valor depois da homologação. Nesta extração, 3.468 dos 4.936 registros (70,3%) já trazem homologado, porque agosto está a alguns meses da coleta. Em publicação da semana corrente o homologado costuma vir vazio, e a comparação entre os dois pede essa defasagem.
- `srp` marca Sistema de Registro de Preços (ata, compra que pode ser parcelada depois).
- O coletor descarta `usuarioNome`. O banco guarda órgão, unidade, valores, datas, modalidade e situação.
- Itens da contratação, fornecedores e uma série de vários meses ficam fora deste recorte.

## Dicionário mínimo

| Campo | Significado |
|---|---|
| `numeroControlePNCP` | Chave da contratação |
| `orgaos.cnpj` | Chave do órgão; `contratacoes.orgaoCnpj` aponta para ela |
| `modalidadeId` | 1, 4, 6, 8, 9, 12, como na lista acima |
| `esferaId` | F federal, E estadual, M municipal, D distrital. N é o código que a API mandou para consórcio e parte das empresas públicas desta janela |
| `poderId` | E, L e J vêm na API junto com o órgão. N é o código mais comum aqui, inclusive em prefeituras; deixei o código como veio |
| `uf` | UF da unidade compradora |

## Testes e CI

`pytest` cobre o achatamento da coleta (incluindo a omissão de `usuarioNome`), a nova tentativa depois de HTTP 429, o esquema das tabelas e as nove consultas numa amostra gerada na hora. O GitHub Actions (`.github/workflows/ci.yml`) instala `requirements.txt`, roda o Ruff e o `pytest`.

```bash
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

## Uso de IA

Parte do código foi escrita com apoio de um agente de IA. Eu defini as perguntas, revisei o código e conferi os resultados das consultas. O agente organizou a coleta, a carga em SQLite, as consultas, os testes e este texto. A decisão de usar só a API pública, e de deixar o CSV fora do Git, é minha.

## Licença

MIT. Veja [LICENSE](LICENSE).
