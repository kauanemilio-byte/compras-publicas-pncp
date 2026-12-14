-- 5. Concentração: fatia do valor estimado que está no 1% maior de certames.
-- Com menos de 100 certames o topo e 1 (o maior). Acima disso, n/100, igual a divisao inteira.
-- Exemplo na amostra sintetica: 5 certames, topo 1, 66,2% do valor.

WITH base AS (
    SELECT valorTotalEstimado AS valor
    FROM contratacoes
    WHERE valorTotalEstimado IS NOT NULL
),
ranked AS (
    SELECT
        valor,
        ROW_NUMBER() OVER (ORDER BY valor DESC) AS pos,
        COUNT(*) OVER () AS n
    FROM base
),
corte AS (
    SELECT
        valor,
        pos,
        n,
        CASE WHEN n < 100 THEN 1 ELSE n / 100 END AS topo
    FROM ranked
)
SELECT
    MAX(n) AS certames_com_valor,
    MAX(topo) AS certames_no_topo,
    ROUND(
        100.0 * SUM(CASE WHEN pos <= topo THEN valor ELSE 0 END) / SUM(valor),
        1
    ) AS pct_valor
FROM corte;
