-- 1. Como se compra: quantidade, valor estimado e mediana do valor, por modalidade.
-- Exemplo na amostra sintetica de tests/test_pipeline.py:
-- Dispensa | 3 | 950 | 475
-- Pregão - Eletrônico | 2 | 400 | 200
-- Inexigibilidade | 1 | 10 | 10

WITH vals AS (
    SELECT modalidadeNome, valorTotalEstimado AS valor
    FROM contratacoes
),
ranked AS (
    SELECT
        modalidadeNome,
        valor,
        ROW_NUMBER() OVER (PARTITION BY modalidadeNome ORDER BY valor) AS rn,
        COUNT(*) OVER (PARTITION BY modalidadeNome) AS n_val
    FROM vals
    WHERE valor IS NOT NULL
),
mediana AS (
    SELECT modalidadeNome, AVG(valor) AS ticket_mediano
    FROM ranked
    WHERE rn IN ((n_val + 1) / 2, (n_val + 2) / 2)
    GROUP BY modalidadeNome
)
SELECT
    v.modalidadeNome,
    COUNT(*) AS qtd,
    ROUND(SUM(v.valor), 2) AS valor_estimado,
    ROUND(MAX(m.ticket_mediano), 2) AS ticket_mediano
FROM vals AS v
LEFT JOIN mediana AS m USING (modalidadeNome)
GROUP BY v.modalidadeNome
ORDER BY qtd DESC, v.modalidadeNome;
