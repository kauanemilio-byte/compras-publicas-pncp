-- 9. Participação de cada modalidade no valor estimado (SUM sobre a janela).
-- Exemplo na amostra sintetica:
-- Dispensa | 69,9%
-- Pregão - Eletrônico | 29,4%
-- Inexigibilidade | 0,7%

SELECT
    modalidadeNome,
    COUNT(*) AS qtd,
    ROUND(SUM(valorTotalEstimado), 2) AS valor_estimado,
    ROUND(
        100.0 * SUM(valorTotalEstimado) / SUM(SUM(valorTotalEstimado)) OVER (),
        1
    ) AS pct_valor
FROM contratacoes
GROUP BY modalidadeNome
ORDER BY pct_valor DESC, modalidadeNome;
