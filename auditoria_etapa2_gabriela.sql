-- TAREFA G1 — 5 queries contra o spb.db.
-- Confira com o "GABARITO G1" impresso por auditoria_etapa2.py.

-- Q1: Quantos leads existem no total? (tabela fato_lead)
SELECT COUNT(*) AS leads
FROM fato_lead;


-- Q2: MRR total (soma de mrr_brl, excluindo situacao='churn') nos meses
--     2025-01, 2025-12 e 2026-06? (tabela fato_mrr_mensal)
SELECT ano_mes, SUM(mrr_brl) AS mrr
FROM fato_mrr_mensal
WHERE situacao != 'churn'
  AND ano_mes IN ('2025-01', '2025-12', '2026-06')
GROUP BY ano_mes
ORDER BY ano_mes;


-- Q3: Win rate (%) por canal, do maior pro menor.
SELECT l.canal, ROUND(AVG(o.resultado = 'ganho') * 100, 1) AS win_pct
FROM fato_oportunidade o
JOIN fato_lead l ON l.lead_id = o.lead_id
WHERE o.resultado != ''
GROUP BY l.canal
ORDER BY win_pct DESC;


-- Q4: Ciclo médio (ciclo_dias) por plano, só dos ganhos.
SELECT plano, ROUND(AVG(ciclo_dias), 1) AS ciclo
FROM fato_oportunidade
WHERE resultado = 'ganho'
GROUP BY plano
ORDER BY ciclo DESC;


-- Q5: As 10 contas ativas com maior MRR. (tabela clientes)
SELECT conta, mrr_brl
FROM clientes
WHERE status = 'ativo'
ORDER BY mrr_brl DESC
LIMIT 10;
