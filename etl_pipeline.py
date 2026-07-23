# -*- coding: utf-8 -*-
"""ETL Etapa 2 — CSVs → spb.db (star schema). DROP e recria tudo."""
import sqlite3
import sys
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).parent
D = BASE / "dados"
DB = BASE / "spb.db"
HOJE = pd.Timestamp("2026-06-30")


def carregar():
    t = {n: pd.read_csv(D / f"{n}.csv") for n in
         ["leads", "oportunidades", "clientes", "eventos_clientes",
          "followups", "referrals", "rodadas_outreach", "propostas_en",
          "tendencias_mercado", "metas"]}
    for c in ["data_criacao", "ts_primeiro_toque", "ts_mql", "ts_sql"]:
        t["leads"][c] = pd.to_datetime(t["leads"][c], errors="coerce")
    for c in ["data_criacao", "data_demo", "data_proposta",
              "data_fechamento", "data_prevista_fechamento"]:
        t["oportunidades"][c] = pd.to_datetime(
            t["oportunidades"][c], errors="coerce")
    t["clientes"]["data_inicio"] = pd.to_datetime(t["clientes"].data_inicio)
    t["eventos_clientes"]["data"] = pd.to_datetime(t["eventos_clientes"].data)
    t["followups"]["data"] = pd.to_datetime(t["followups"].data)
    return t


def dim_tempo():
    dias = pd.date_range("2023-07-01", "2026-06-30")
    return pd.DataFrame({
        "data": dias.strftime("%Y-%m-%d"), "ano": dias.year,
        "mes": dias.month, "ano_mes": dias.strftime("%Y-%m"),
        "trimestre": dias.quarter,
        "semana_iso": [d.isocalendar()[1] for d in dias]})


def fato_mrr_mensal(ev):
    """Snapshot cliente×mês com situacao (novo/existente/expansao/
    contracao/churn no mês do evento)."""
    linhas = []
    ev = ev.sort_values("data")
    fim = pd.Period("2026-06")
    for cid, grupo in ev.groupby("cliente_id"):
        mrr, situ_mes = 0.0, {}
        inicio = None
        for _, e in grupo.iterrows():
            p = e.data.to_period("M")
            if e.tipo == "inicio":
                mrr, inicio = e.mrr_delta_brl, p
                situ_mes[p] = "novo"
            elif e.tipo == "upgrade":
                mrr += e.mrr_delta_brl
                situ_mes[p] = "expansao"
            elif e.tipo == "downgrade":
                mrr += e.mrr_delta_brl
                situ_mes[p] = "contracao"
            elif e.tipo == "churn":
                situ_mes[p] = "churn"
                fim_cli = p
        fim_cli = situ_mes and ("churn" in situ_mes.values() and
                                max(k for k, v in situ_mes.items()
                                    if v == "churn") or fim) or fim
        # reconstrói mês a mês
        mrr_run, p = 0.0, inicio
        eventos_p = {e.data.to_period("M"): None for _, e in grupo.iterrows()}
        while p is not None and p <= fim:
            deltas = grupo[grupo.data.dt.to_period("M") == p]
            for _, e in deltas.iterrows():
                mrr_run += e.mrr_delta_brl if e.tipo != "churn" else \
                    e.mrr_delta_brl
            situ = situ_mes.get(p, "existente")
            linhas.append({"ano_mes": str(p), "cliente_id": cid,
                           "mrr_brl": round(max(mrr_run, 0), 2),
                           "situacao": situ})
            if situ == "churn":
                break
            p += 1
    return pd.DataFrame(linhas)


def main():
    t = carregar()
    ld, op = t["leads"], t["oportunidades"]

    # dims
    vendedores = (
        [{"nome": n, "papel": "SDR", "bilingue": 0} for n in
         ["Ana Costa", "Bruno Lima", "Carla Nunes", "Diego Rocha"]] +
        [{"nome": n, "papel": "AE", "bilingue": 0} for n in
         ["Elisa Prado", "Felipe Souza"]] +
        [{"nome": "Marina Torres", "papel": "AE", "bilingue": 1},
         {"nome": "Paulo Dias", "papel": "CS", "bilingue": 0}])
    dim_vendedor = pd.DataFrame(vendedores)
    dim_vendedor.insert(0, "vendedor_id", range(1, len(vendedores) + 1))
    dim_canal = pd.DataFrame([
        {"canal_id": 1, "canal": "inbound", "custo_mensal_brl": 8000},
        {"canal_id": 2, "canal": "outbound", "custo_mensal_brl": 12000},
        {"canal_id": 3, "canal": "parceiros", "custo_mensal_brl": 4000},
        {"canal_id": 4, "canal": "referral", "custo_mensal_brl": 1000}])
    dim_plano = pd.DataFrame([
        {"plano_id": 1, "plano": "Starter", "preco_brl": 297, "preco_usd": 59},
        {"plano_id": 2, "plano": "Pro", "preco_brl": 790, "preco_usd": 159},
        {"plano_id": 3, "plano": "Business", "preco_brl": 1990,
         "preco_usd": 399}])

    # fato_lead + derivadas
    fl = ld.copy()
    sys.path.insert(0, str(BASE))
    from gerar_dados import horas_uteis_entre
    fl["horas_uteis_primeiro_toque"] = fl.apply(
        lambda r: round(horas_uteis_entre(r.data_criacao.to_pydatetime(),
                                          r.ts_primeiro_toque.to_pydatetime()),
                        2) if pd.notna(r.ts_primeiro_toque) else None, axis=1)
    fl["dentro_sla"] = (fl.horas_uteis_primeiro_toque <= 4).astype(int)
    fl["virou_mql"] = fl.estagio_final.isin(["mql", "sql"]).astype(int)
    fl["virou_sql"] = (fl.estagio_final == "sql").astype(int)

    # fato_oportunidade + derivadas
    fo = op.copy()
    fo["ciclo_dias"] = (fo.data_fechamento - fo.data_criacao).dt.days
    ultima = fo[["data_criacao", "data_demo", "data_proposta",
                 "data_fechamento"]].max(axis=1)
    fo["dias_parada"] = (HOJE - ultima).dt.days.where(
        fo.resultado.fillna("") == "", None)

    fmrr = fato_mrr_mensal(t["eventos_clientes"])

    con = sqlite3.connect(DB)
    for nome, df in [
            ("dim_vendedor", dim_vendedor), ("dim_canal", dim_canal),
            ("dim_plano", dim_plano), ("dim_tempo", dim_tempo()),
            ("fato_lead", fl), ("fato_oportunidade", fo),
            ("fato_mrr_mensal", fmrr), ("fato_followup", t["followups"]),
            ("fato_outreach", t["rodadas_outreach"]),
            ("fato_referral", t["referrals"]),
            ("fato_tendencia", t["tendencias_mercado"]),
            ("fato_proposta_en", t["propostas_en"]),
            ("metas", t["metas"]),
            ("clientes", t["clientes"]),
            ("eventos_clientes", t["eventos_clientes"])]:
        df2 = df.copy()
        for c in df2.columns:
            if pd.api.types.is_datetime64_any_dtype(df2[c]):
                df2[c] = df2[c].dt.strftime("%Y-%m-%d %H:%M")
        df2.to_sql(nome, con, if_exists="replace", index=False)
    con.execute("DROP VIEW IF EXISTS v_conciliacao")
    con.execute("""
        CREATE VIEW v_conciliacao AS
        SELECT g.ano_mes, g.ganhos, COALESCE(n.novos, 0) AS novos_clientes
        FROM (SELECT substr(data_fechamento,1,7) AS ano_mes, COUNT(*) ganhos
              FROM fato_oportunidade WHERE resultado='ganho'
              GROUP BY 1) g
        LEFT JOIN (SELECT substr(data_inicio,1,7) AS ano_mes, COUNT(*) novos
                   FROM clientes GROUP BY 1) n USING (ano_mes)""")
    con.commit()
    con.close()
    print(f"OK — spb.db gravado ({DB.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
