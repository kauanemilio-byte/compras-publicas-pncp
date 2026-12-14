-- 6. Prazo de propostas por modalidade: mediana dos dias entre publicação e encerramento.
-- Exemplo na amostra sintetica:
-- Dispensa | 3
-- Pregão - Eletrônico | 9
-- Inexigibilidade | 20

WITH prazos AS (
    SELECT
        modalidadeNome,
        julianday(dataEncerramentoProposta) - julianday(dataPublicacaoPncp) AS prazo_dias
    FROM contratacoes
    WHERE dataEncerramentoProposta IS NOT NULL
      AND dataPublicacaoPncp IS NOT NULL
),
ranked AS (
    SELECT
        modalidadeNome,
        prazo_dias,
        ROW_NUMBER() OVER (PARTITION BY modalidadeNome ORDER BY prazo_dias) AS rn,
        COUNT(*) OVER (PARTITION BY modalidadeNome) AS n
    FROM prazos
    WHERE prazo_dias IS NOT NULL
)
SELECT
    modalidadeNome,
    ROUND(AVG(prazo_dias), 1) AS mediana_dias,
    MAX(n) AS qtd
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY modalidadeNome
ORDER BY mediana_dias, modalidadeNome;
