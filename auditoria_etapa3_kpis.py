# -*- coding: utf-8 -*-
"""Harness da Auditoria 3 — PRONTO, não reescrever.
Anti-erro-duplo: referência = pandas sobre os CSVs; app = SQL no spb.db.
As páginas DEVEM usar as queries de QUERIES (importar daqui). Rodar este
script compara cada KPI SQL contra o recálculo independente. Exit 1 se divergir."""
import sqlite3
import sys
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = Path(__file__).parent
con = sqlite3.connect(B / "spb.db")
D = B / "dados"

QUERIES = {  # nome: SQL usado pelo app (páginas importam daqui!)
    "mrr_atual": """SELECT SUM(CASE WHEN situacao='churn' THEN 0 ELSE mrr_brl
        END) v FROM fato_mrr_mensal WHERE ano_mes='2026-06'""",
    "clientes_ativos": "SELECT COUNT(*) v FROM clientes WHERE status='ativo'",
    "total_leads": "SELECT COUNT(*) v FROM fato_lead",
    "pct_sla": "SELECT AVG(dentro_sla)*1.0 v FROM fato_lead",
    "win_rate": """SELECT AVG(resultado='ganho')*1.0 v FROM fato_oportunidade
        WHERE data_proposta IS NOT NULL AND COALESCE(resultado,'')!=''""",
    "ciclo_medio": """SELECT AVG(ciclo_dias) v FROM fato_oportunidade
        WHERE resultado='ganho'""",
    "pipeline_aberto": """SELECT SUM(mrr_brl) v FROM fato_oportunidade
        WHERE COALESCE(resultado,'')='' AND mrr_brl IS NOT NULL""",
    "mrr_novo_jun26": """SELECT SUM(mrr_brl) v FROM fato_mrr_mensal
        WHERE ano_mes='2026-06' AND situacao='novo'""",
    "leads_referral": "SELECT COUNT(*) v FROM fato_lead WHERE canal='referral'",
    "propostas_en": "SELECT COUNT(*) v FROM fato_proposta_en",
    "fu_sem_resposta": """SELECT COUNT(*) v FROM fato_followup
        WHERE resultado='sem_resposta'""",
    "opps_paradas_14": """SELECT COUNT(*) v FROM fato_oportunidade
        WHERE COALESCE(resultado,'')='' AND dias_parada>=14""",
}


def refs():
    """Recálculo independente (pandas/CSVs)."""
    ld = pd.read_csv(D / "leads.csv", parse_dates=["data_criacao"])
    op = pd.read_csv(D / "oportunidades.csv",
                     parse_dates=["data_criacao", "data_demo",
                                  "data_proposta", "data_fechamento"])
    cl = pd.read_csv(D / "clientes.csv")
    ev = pd.read_csv(D / "eventos_clientes.csv", parse_dates=["data"])
    fu = pd.read_csv(D / "followups.csv")
    import gerar_dados as g
    ld2 = pd.read_csv(D / "leads.csv")
    horas = [g.horas_uteis_entre(pd.Timestamp(a).to_pydatetime(),
                                 pd.Timestamp(b).to_pydatetime())
             for a, b in zip(ld2.data_criacao, ld2.ts_primeiro_toque)]
    mrr_run = ev.assign(am=ev.data.dt.strftime("%Y-%m")) \
        .groupby("am").mrr_delta_brl.sum().cumsum()
    mrr_run = mrr_run.reindex(
        pd.period_range(mrr_run.index.min(), "2026-06").strftime("%Y-%m"),
        method="ffill")
    fech = op[op.resultado.fillna("") != ""]
    aberto = op[op.resultado.fillna("") == ""]
    ult = op[["data_criacao", "data_demo", "data_proposta",
              "data_fechamento"]].max(axis=1)
    paradas = ((pd.Timestamp("2026-06-30") - ult).dt.days >= 14) & \
        (op.resultado.fillna("") == "")
    novos_jun = cl[cl.data_inicio.str.startswith("2026-06")].mrr_brl.sum()
    return {
        "mrr_atual": mrr_run["2026-06"],
        "clientes_ativos": (cl.status == "ativo").sum(),
        "total_leads": len(ld),
        "pct_sla": (pd.Series(horas) <= 4).mean(),
        "win_rate": (fech[fech.data_proposta.notna()].resultado
                     == "ganho").mean(),
        "ciclo_medio": (op[op.resultado == "ganho"].data_fechamento -
                        op[op.resultado == "ganho"].data_criacao)
        .dt.days.mean(),
        "pipeline_aberto": aberto.mrr_brl.sum(),
        "mrr_novo_jun26": novos_jun,
        "leads_referral": (ld.canal == "referral").sum(),
        "propostas_en": len(pd.read_csv(D / "propostas_en.csv")),
        "fu_sem_resposta": (fu.resultado == "sem_resposta").sum(),
        "opps_paradas_14": paradas.sum(),
    }


if __name__ == "__main__":
    esperado, falhas = refs(), []
    for nome, sql in QUERIES.items():
        app = pd.read_sql(sql, con).iloc[0, 0] or 0
        ref = esperado[nome] or 0
        ok = abs(float(app) - float(ref)) <= max(0.01, abs(ref) * 0.001)
        print(f"[{'PASSOU' if ok else 'FALHOU'}] {nome}: app={app:.2f} "
              f"ref={ref:.2f}")
        if not ok:
            falhas.append(nome)
    print("KPIs: " + ("VERDE" if not falhas else f"FALHOU {falhas}"))
    sys.exit(1 if falhas else 0)
