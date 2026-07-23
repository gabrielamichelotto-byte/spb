# -*- coding: utf-8 -*-
"""Funil & Pipeline — conversão, SLA, cobertura e aging."""
import streamlit as st
import plotly.graph_objects as go
from paginas_lib import (exigir_login, preparar_pagina, kpi_cards, divisor,
                         consultar, grafico, legenda, insight, tons_marrom,
                         fmt_brl, fmt_pct, fmt_int, ESPRESSO, BOM, RUIM,
                         CARAMELO, MARROM_SUAVE, GRADE)
from i18n import t
from auditoria_etapa3_kpis import QUERIES

exigir_login()
preparar_pagina("funil")

# ---- dados ----
total_leads = consultar(QUERIES["total_leads"]).iloc[0, 0]
pct_sla = consultar(QUERIES["pct_sla"]).iloc[0, 0]
pipeline_aberto = consultar(QUERIES["pipeline_aberto"]).iloc[0, 0]
opps_paradas = consultar(QUERIES["opps_paradas_14"]).iloc[0, 0]

# conversão etapa a etapa
funil = consultar("""
    SELECT COUNT(*) AS leads,
           SUM(virou_mql) AS mql,
           SUM(virou_sql) AS sql_stage
    FROM fato_lead
""").iloc[0]
demos = consultar("SELECT COUNT(*) v FROM fato_oportunidade WHERE data_demo IS NOT NULL").iloc[0, 0]
propostas = consultar("SELECT COUNT(*) v FROM fato_oportunidade WHERE data_proposta IS NOT NULL").iloc[0, 0]
ganhos = consultar("SELECT COUNT(*) v FROM fato_oportunidade WHERE resultado='ganho'").iloc[0, 0]

# meta mensal pra coverage (quota de MRR novo do time, último mês)
meta_mensal = consultar(
    "SELECT quota_valor v FROM metas WHERE mes='2026-06' AND papel='TIME' "
    "AND quota_tipo='mrr_novo_brl'"
).iloc[0, 0] or 1
coverage = (pipeline_aberto or 0) / meta_mensal

en = t("funil") == "Funnel & pipeline"

# ---- KPIs ----
kpi_cards([
    ("Leads", fmt_int(total_leads), None, None,
     "Total de contatos que entraram no funil no período."
     if not en else "Total contacts that entered the funnel in the period."),
    ("SLA 4h", fmt_pct(pct_sla, 0),
     "within target" if en else "dentro da meta", pct_sla >= 0.85,
     "% de leads com 1º contato dentro de 4h úteis (meta ≥ 85%)."
     if not en else "% of leads first contacted within 4 business hours "
     "(target ≥ 85%)."),
    ("Pipeline", fmt_brl(pipeline_aberto),
     f"cobertura {coverage:.1f}x" if not en else f"coverage {coverage:.1f}x",
     coverage >= 3,
     "Soma do MRR de negócios em aberto. Cobertura = quantas vezes isso "
     "cobre a meta do mês (alvo ≥ 3x)."
     if not en else "Sum of open-deal MRR. Coverage = how many times it "
     "covers the monthly quota (target ≥ 3x)."),
    ("Aging 14d+", fmt_int(opps_paradas),
     "stalled deals" if en else "negócios parados",
     opps_paradas == 0,
     "Negócios abertos sem movimento há 14 dias ou mais."
     if not en else "Open deals with no activity for 14+ days."),
])

divisor()

# ---- Funil (barras horizontais finas, ordem natural: Lead -> Ganho) ----
estagios_nat = ["Lead", "MQL", "SQL", "Demo", "Proposta", "Ganho"]
valores_nat = [int(funil["leads"]), int(funil["mql"]), int(funil["sql_stage"]),
               int(demos), int(propostas), int(ganhos)]
# conversao vs etapa anterior (sempre <= 100%, primeira etapa sem comparativo)
conv_pct = [None] + [
    valores_nat[i] / valores_nat[i - 1] for i in range(1, len(valores_nat))
]

# exibe com Lead no topo (ordem invertida só no eixo, dado já está correto)
estagios = estagios_nat[::-1]
valores = valores_nat[::-1]
conv_pct_disp = conv_pct[::-1]

# cor: rampa da marca, mais escuro embaixo (Lead) → claro no topo (Ganho)
cores_funil = tons_marrom(len(estagios))[::-1]
hov = ("<b>%{y}</b><br>Volume: %{x:,}"
       "<br>Conversão vs etapa anterior: %{customdata:.0%}<extra></extra>"
       if not en else
       "<b>%{y}</b><br>Volume: %{x:,}"
       "<br>Conversion vs previous stage: %{customdata:.0%}<extra></extra>")
fig_funil = go.Figure(go.Bar(
    y=estagios, x=valores, orientation="h",
    marker=dict(color=cores_funil, line=dict(width=0)),
    width=0.55,
    text=[f"{v:,}".replace(",", ".") for v in valores],
    textposition="outside", textfont=dict(color=ESPRESSO, size=13),
    customdata=[p if p is not None else 0 for p in conv_pct_disp],
    hovertemplate=hov,
))
fig_funil.update_layout(
    xaxis=dict(visible=False, range=[0, max(valores) * 1.22]),
    yaxis=dict(autorange="reversed"),
    bargap=0.35,
    margin=dict(l=10, r=60, t=10, b=10),
)
grafico(fig_funil,
        titulo="Funil de conversão" if not en else "Conversion funnel",
        sub="Volume por etapa · passe o mouse p/ ver a conversão" if not en
        else "Volume by stage · hover for conversion rate",
        altura=340)
conv_total = valores_nat[-1] / valores_nat[0]
tot_leads = f"{valores_nat[0]:,}".replace(",", ".")
# mesma definição de win rate do KPI da pág. 3 (ganhos / propostas fechadas)
win_rate = consultar(
    "SELECT AVG(resultado='ganho')*1.0 v FROM fato_oportunidade "
    "WHERE data_proposta IS NOT NULL AND COALESCE(resultado,'')!=''"
).iloc[0, 0]
insight(
    f"~{conv_total*100:.0f} em cada 100 leads viram cliente — normal em B2B, "
    f"onde o topo filtra muito. A força está adiante: das propostas "
    f"enviadas, {win_rate*100:.0f}% fecham." if not en else
    f"~{conv_total*100:.0f} of every 100 leads become customers — normal in "
    f"B2B, where the top filters hard. The strength is downstream: of the "
    f"proposals sent, {win_rate*100:.0f}% close.")

if not en:
    legenda([
        ("Lead", "— contato que entrou no funil"),
        ("MQL", "— qualificado pelo perfil (Marketing Qualified Lead)"),
        ("SQL", "— qualificado pelo vendedor (Sales Qualified Lead)"),
        ("Demo", "— apresentação do produto"),
        ("Proposta", "— orçamento enviado"),
        ("Ganho", "— contrato assinado"),
    ])
else:
    legenda([
        ("Lead", "— contact that entered the funnel"),
        ("MQL", "— Marketing Qualified Lead (fits the profile)"),
        ("SQL", "— Sales Qualified Lead (vetted by a rep)"),
        ("Demo", "— product walkthrough"),
        ("Proposal", "— quote sent"),
        ("Won", "— contract signed"),
    ])

divisor()

# ---- Win rate por canal (mesma definição: ganhos / propostas fechadas) ----
conv_canal = consultar("""
    SELECT l.canal,
           COUNT(*) AS total,
           SUM(CASE WHEN o.resultado='ganho' THEN 1 ELSE 0 END) AS ganhos
    FROM fato_oportunidade o
    JOIN fato_lead l ON l.lead_id = o.lead_id
    WHERE o.data_proposta IS NOT NULL AND COALESCE(o.resultado, '') != ''
    GROUP BY l.canal ORDER BY ganhos*1.0/total DESC
""")
conv_canal["win_rate"] = conv_canal["ganhos"] / conv_canal["total"]
conv_canal["canal_lbl"] = conv_canal["canal"].str.capitalize()

col1, col2 = st.columns(2)
with col1:
    fig_canal = go.Figure(go.Bar(
        x=conv_canal["canal_lbl"], y=conv_canal["win_rate"],
        text=[f"{v:.0%}" for v in conv_canal["win_rate"]],
        textposition="outside",
        marker_color=tons_marrom(len(conv_canal)),
        hovertemplate=("<b>%{x}</b><br>Win rate: %{y:.1%}<extra></extra>"
                       if not en else
                       "<b>%{x}</b><br>Win rate: %{y:.1%}<extra></extra>"),
    ))
    fig_canal.update_layout(yaxis_tickformat=".0%",
                            yaxis=dict(range=[0, conv_canal["win_rate"].max() * 1.25]))
    grafico(fig_canal,
            titulo="Win rate por canal" if not en else "Win rate by channel",
            sub="Ganhos ÷ propostas fechadas, por canal" if not en
            else "Won ÷ closed proposals, by channel")
    lider = conv_canal.iloc[0]
    pior = conv_canal.iloc[-1]
    mult = lider["win_rate"] / pior["win_rate"] if pior["win_rate"] else 0
    insight(
        f"{lider['canal_lbl']} fecha a {lider['win_rate']:.0%} contra "
        f"{pior['win_rate']:.0%} do {pior['canal_lbl']} — {mult:.1f}× a "
        f"diferença. Ranking esperado, mas o outbound ainda traz volume."
        if not en else
        f"{lider['canal_lbl']} closes at {lider['win_rate']:.0%} vs "
        f"{pior['win_rate']:.0%} for {pior['canal_lbl']} — a {mult:.1f}× gap. "
        f"Expected ranking, though outbound still drives volume.")

# ---- SLA por SDR ----
with col2:
    sla_sdr = consultar("""
        SELECT sdr, AVG(dentro_sla)*1.0 AS pct_sla, COUNT(*) AS leads
        FROM fato_lead GROUP BY sdr ORDER BY pct_sla DESC
    """)
    fig_sla = go.Figure(go.Bar(
        x=sla_sdr["sdr"], y=sla_sdr["pct_sla"],
        text=[f"{v:.0%}" for v in sla_sdr["pct_sla"]],
        textposition="outside",
        marker_color=CARAMELO,
        hovertemplate="<b>%{x}</b><br>SLA: %{y:.1%}<extra></extra>",
    ))
    # meta de 85% como linha de referência (em vez de cor verde/vermelho)
    fig_sla.add_hline(y=0.85, line_dash="dash", line_color=MARROM_SUAVE,
                      annotation_text="meta 85%" if not en else "target 85%",
                      annotation_position="top left",
                      annotation_font=dict(size=11, color=MARROM_SUAVE))
    fig_sla.update_layout(yaxis_tickformat=".0%",
                          yaxis=dict(range=[0, 1.1]))
    grafico(fig_sla,
            titulo="SLA 4h por SDR" if not en else "4h SLA by SDR",
            sub="Meta: 85% dos leads no prazo" if not en
            else "Target: 85% of leads on time")
    acima = int((sla_sdr["pct_sla"] >= 0.85).sum())
    insight(
        f"{acima} de {len(sla_sdr)} SDRs batem a meta de 85% (linha "
        f"tracejada). Time responde rápido ao lead novo."
        if not en else
        f"{acima} of {len(sla_sdr)} SDRs hit the 85% target (dashed line). "
        f"The team responds fast to new leads.")
