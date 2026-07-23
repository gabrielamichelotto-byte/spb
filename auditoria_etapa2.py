# -*- coding: utf-8 -*-
"""Auditoria Etapa 2 — banco vs CSVs. Exit 1 se falhar.
As 5 queries didáticas são TAREFA G1 DA GABRIELA
(auditoria_etapa2_gabriela.sql) — aqui fica o gabarito numérico."""
import sqlite3
import sys
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).parent
con = sqlite3.connect(BASE / "spb.db")
falhas = []


def check(nome, ok, detalhe=""):
    print(f"[{'PASSOU' if ok else 'FALHOU'}] {nome} {detalhe}")
    if not ok:
        falhas.append(nome)


def q(sql):
    return pd.read_sql(sql, con)


# 1. contagens CSV == tabela
pares = {"leads": "fato_lead", "oportunidades": "fato_oportunidade",
         "followups": "fato_followup", "referrals": "fato_referral",
         "rodadas_outreach": "fato_outreach",
         "propostas_en": "fato_proposta_en",
         "tendencias_mercado": "fato_tendencia", "metas": "metas",
         "clientes": "clientes", "eventos_clientes": "eventos_clientes"}
for csv, tab in pares.items():
    n_csv = len(pd.read_csv(BASE / "dados" / f"{csv}.csv"))
    n_db = q(f"SELECT COUNT(*) n FROM {tab}").n[0]
    check(f"1. {csv} == {tab}", n_csv == n_db, f"({n_csv} vs {n_db})")

# 2. fato_mrr_mensal vs curva dos eventos (tolerância R$ 1)
ev = pd.read_csv(BASE / "dados" / "eventos_clientes.csv",
                 parse_dates=["data"])
serie = ev.assign(am=ev.data.dt.strftime("%Y-%m")) \
    .groupby("am").mrr_delta_brl.sum().cumsum()
serie = serie.reindex(pd.period_range(serie.index.min(), "2026-06")
                      .strftime("%Y-%m"), method="ffill")
fm = q("""SELECT ano_mes, SUM(CASE WHEN situacao='churn' THEN 0
          ELSE mrr_brl END) mrr FROM fato_mrr_mensal GROUP BY 1""") \
    .set_index("ano_mes").mrr
diff = (serie - fm.reindex(serie.index).ffill()).abs().max()
check("2. fato_mrr_mensal == curva eventos", diff <= 1.0,
      f"(desvio máx R$ {diff:.2f})")

# 3. conciliação ganhos == novos clientes
vc = q("SELECT * FROM v_conciliacao WHERE ganhos != novos_clientes")
check("3. v_conciliacao zero divergência", len(vc) == 0)

# 4. FKs órfãs
check("4. opp→lead sem órfã", q(
    """SELECT COUNT(*) n FROM fato_oportunidade o LEFT JOIN fato_lead l
       ON o.lead_id=l.lead_id WHERE l.lead_id IS NULL""").n[0] == 0)
check("4. cliente→opp sem órfã", q(
    """SELECT COUNT(*) n FROM clientes c LEFT JOIN fato_oportunidade o
       ON c.opp_id=o.opp_id WHERE o.opp_id IS NULL""").n[0] == 0)

# 5. tipos numéricos
for tab, col in [("fato_oportunidade", "mrr_brl"),
                 ("fato_mrr_mensal", "mrr_brl"),
                 ("fato_lead", "score")]:
    tipo = q(f"SELECT typeof({col}) t FROM {tab} WHERE {col} IS NOT NULL "
             f"LIMIT 1").t[0]
    check(f"5. {tab}.{col} numérico", tipo in ("real", "integer"), f"({tipo})")

# 6. derivadas coerentes
check("6. dentro_sla consistente", q(
    """SELECT COUNT(*) n FROM fato_lead WHERE
       (horas_uteis_primeiro_toque<=4) != dentro_sla""").n[0] == 0)
check("6. ciclo_dias só em fechadas", q(
    """SELECT COUNT(*) n FROM fato_oportunidade
       WHERE resultado IS NOT NULL AND resultado!=''
       AND ciclo_dias IS NULL""").n[0] == 0)

# Gabarito p/ G1 (Gabriela confere as queries dela com estes números)
print("\n--- GABARITO G1 (confira suas queries) ---")
print(q("SELECT COUNT(*) leads FROM fato_lead").to_string(index=False))
print(q("""SELECT substr(ano_mes,1,7) mes, ROUND(SUM(CASE WHEN
    situacao='churn' THEN 0 ELSE mrr_brl END)) mrr FROM fato_mrr_mensal
    WHERE ano_mes IN ('2025-01','2025-12','2026-06')
    GROUP BY 1""").to_string(index=False))
print(q("""SELECT l.canal, ROUND(AVG(o.resultado='ganho')*100,1) win_pct
    FROM fato_oportunidade o JOIN fato_lead l USING(lead_id)
    WHERE o.resultado!='' GROUP BY 1 ORDER BY 2 DESC""")
    .to_string(index=False))
print(q("""SELECT plano, ROUND(AVG(ciclo_dias),1) ciclo FROM
    fato_oportunidade WHERE resultado='ganho' GROUP BY 1""")
    .to_string(index=False))
print(q("""SELECT conta, mrr_brl FROM clientes WHERE status='ativo'
    ORDER BY mrr_brl DESC LIMIT 10""").to_string(index=False))

print(f"\n{'=' * 50}\n"
      f"{'AUDITORIA 2: VERDE' if not falhas else 'FALHOU: ' + str(falhas)}")
sys.exit(1 if falhas else 0)
