-- 8. Quem lidera o valor estimado em cada UF (CTE e RANK).
-- Para o ranking completo, apague o filtro posicao_na_uf = 1.
-- Exemplo na amostra sintetica: um orgao por UF, todos na posicao 1.

WITH totais AS (
    SELECT
        o.razaoSocial,
        c.uf,
        ROUND(SUM(c.valorTotalEstimado), 2) AS valor_estimado
    FROM contratacoes AS c
    JOIN orgaos AS o ON o.cnpj = c.orgaoCnpj
    GROUP BY o.cnpj, o.razaoSocial, c.uf
),
ranking AS (
    SELECT
        uf,
        razaoSocial,
        valor_estimado,
        RANK() OVER (PARTITION BY uf ORDER BY valor_estimado DESC) AS posicao_na_uf
    FROM totais
)
SELECT uf, razaoSocial, valor_estimado, posicao_na_uf
FROM ranking
WHERE posicao_na_uf = 1
ORDER BY valor_estimado DESC, uf;
