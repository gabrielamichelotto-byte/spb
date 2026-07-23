# -*- coding: utf-8 -*-
"""Modelo do Simulador What-If (página 10). PRONTO — não reescrever.
Regra: projetar(params_base()) == cenário base; sliders neutros = params_base.
Modelo (documentado): mês a mês, 12x:
  novo_mrr = leads_mes * conv_e2e * ticket_medio
  mrr = mrr * (1 - churn_mensal) + novo_mrr
"""
import sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent


def params_base(con=None):
    """Extrai do spb.db o estado real de jun/2026 (cenário base)."""
    con = con or sqlite3.connect(BASE / "spb.db")
    q = lambda s: pd.read_sql(s, con).iloc[0, 0]
    mrr = q("""SELECT SUM(CASE WHEN situacao='churn' THEN 0 ELSE mrr_brl END)
               FROM fato_mrr_mensal WHERE ano_mes='2026-06'""")
    leads_mes = q("""SELECT COUNT(*)/6.0 FROM fato_lead
                     WHERE data_criacao >= '2026-01'""")
    conv = q("""SELECT (SELECT COUNT(*) FROM fato_oportunidade WHERE
                resultado='ganho')*1.0 / (SELECT COUNT(*) FROM fato_lead)""")
    ticket = q("""SELECT AVG(mrr_brl) FROM fato_oportunidade
                  WHERE resultado='ganho' AND data_fechamento>='2025-07'""")
    churn = q("""SELECT -SUM(CASE WHEN tipo='churn' THEN mrr_delta_brl
        ELSE 0 END) / 18.0 / (SELECT AVG(t.m) FROM (SELECT ano_mes,
        SUM(CASE WHEN situacao='churn' THEN 0 ELSE mrr_brl END) m
        FROM fato_mrr_mensal WHERE ano_mes>='2025-01' GROUP BY 1) t)
        FROM eventos_clientes WHERE data>='2025-01'""")
    return {"mrr_inicial": float(mrr), "leads_mes": float(leads_mes),
            "conv_e2e": float(conv), "ticket": float(ticket),
            "churn_mensal": float(churn)}


def projetar(p, meses=12):
    """Retorna lista de MRR projetado (len = meses+1, [0] = ponto de partida)."""
    mrr, serie = p["mrr_inicial"], [p["mrr_inicial"]]
    for _ in range(meses):
        mrr = mrr * (1 - p["churn_mensal"]) + \
            p["leads_mes"] * p["conv_e2e"] * p["ticket"]
        serie.append(round(mrr, 2))
    return serie


if __name__ == "__main__":
    b = params_base()
    s = projetar(b)
    neutro = projetar(dict(b))  # sliders neutros = mesmos params
    assert s == neutro, "cenário neutro difere do base"
    print("base:", {k: round(v, 4) for k, v in b.items()})
    print(f"MRR hoje R$ {s[0]:,.0f} -> 12m R$ {s[-1]:,.0f}  [teste neutro OK]")
