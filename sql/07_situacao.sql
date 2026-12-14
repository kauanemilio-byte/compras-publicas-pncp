-- 7. Situação dos certames.
-- Exemplo na amostra sintetica:
-- Divulgada no PNCP | 4
-- Anulada | 1
-- Homologada | 1

SELECT
    situacaoCompraNome,
    COUNT(*) AS qtd
FROM contratacoes
GROUP BY situacaoCompraNome
ORDER BY qtd DESC, situacaoCompraNome;
