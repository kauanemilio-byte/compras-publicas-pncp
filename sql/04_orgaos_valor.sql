-- 4. Quais órgãos concentram o valor estimado.
-- Exemplo na amostra sintetica:
-- ORGAO B | 950
-- ORGAO A | 400
-- ORGAO C | 10

SELECT
    o.razaoSocial,
    o.cnpj,
    o.esferaId,
    COUNT(*) AS qtd,
    ROUND(SUM(c.valorTotalEstimado), 2) AS valor_estimado
FROM contratacoes AS c
JOIN orgaos AS o ON o.cnpj = c.orgaoCnpj
GROUP BY o.cnpj, o.razaoSocial, o.esferaId
ORDER BY valor_estimado DESC, o.razaoSocial
LIMIT 10;
