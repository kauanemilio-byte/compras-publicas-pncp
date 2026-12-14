-- 3. Onde: quantidade e valor estimado por UF (até 10 UFs).
-- Exemplo na amostra sintetica:
-- DF | 3 | 950
-- AC | 2 | 400
-- SP | 1 | 10

SELECT
    uf,
    COUNT(*) AS qtd,
    ROUND(SUM(valorTotalEstimado), 2) AS valor_estimado
FROM contratacoes
GROUP BY uf
ORDER BY qtd DESC, uf
LIMIT 10;
