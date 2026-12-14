-- 2. Quem compra: quantidade e valor por esfera e poder do órgão.
-- Exemplo na amostra sintetica:
-- F | E | 3 | 950
-- M | E | 2 | 400
-- E | E | 1 | 10

SELECT
    o.esferaId,
    o.poderId,
    COUNT(*) AS qtd,
    ROUND(SUM(c.valorTotalEstimado), 2) AS valor_estimado
FROM contratacoes AS c
JOIN orgaos AS o ON o.cnpj = c.orgaoCnpj
GROUP BY o.esferaId, o.poderId
ORDER BY qtd DESC, o.esferaId, o.poderId;
