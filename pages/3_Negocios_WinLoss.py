# -*- coding: utf-8 -*-
"""Negócios & Win/Loss — win rate, ciclo, motivos de perda, propostas EN."""
import streamlit as st
import plotly.graph_objects as go
from paginas_lib import (exigir_login, preparar_pagina, kpi_cards, divisor,
                         consultar, grafico, insight, tons_marrom, fmt_brl,
                         fmt_pct, fmt_int, ESPRESSO, BOM, RUIM, CARAMELO,
                         MARROM_SUAVE)
from i18n import t
from auditoria_etapa3_kpis import QUERIES

exigir_login()
preparar_pagina("negocios")

en = t("negocios") == "Deals & win/loss"

# ---- dados ----
win_rate = consultar(QUERIES["win_rate"]).iloc[0, 0]
ciclo_medio = consultar(QUERIES["ciclo_medio"]).iloc[0, 0]
propostas_en_n = consultar(QUERIES["propostas_en"]).iloc[0, 0]
mrr_novo = consultar(QUERIES["mrr_novo_jun26"]).iloc[0, 0]

# ---- KPIs ----
kpi_cards([
    ("Win rate (propostas)", fmt_pct(win_rate, 1), None, win_rate >= 0.30,
     "Ganhos ÷ propostas fechadas (enviadas que já tiveram desfecho). "
     "Mesma definição em todos os gráficos do painel."
     if not en else "Won ÷ closed proposals (sent proposals already "
     "decided). Same definition across every chart in the app."),
    ("Ciclo médio" if not en else "Avg cycle",
     f"{ciclo_medio:.0f} dias" if not en else f"{ciclo_medio:.0f}d",
     None, None,
     "Dias entre o SQL (lead qualificado) e o fechamento do negócio."
     if not en else "Days from SQL (qualified lead) to deal close."),
    ("MRR novo — jun/26" if not en else "New MRR — Jun/26",
     fmt_brl(mrr_novo), None, None,
     "Receita recorrente trazida por clientes novos em junho/2026."
     if not en else "Recurring revenue from new customers in June 2026."),
    ("Propostas EN" if not en else "EN proposals",
     fmt_int(propostas_en_n), None, None,
     "Propostas comerciais em inglês, para contas internacionais."
     if not en else "Commercial proposals in English, for intl accounts."),
])

divisor()

col1, col2 = st.columns(2)

# ---- Win rate por plano ----
with col1:
    # win rate = ganhos / propostas fechadas (mesma definição do KPI e da
    # página de funil — win rate sobre propostas enviadas).
    wr_plano = consultar("""
        SELECT plano,
               AVG(resultado='ganho')*1.0 AS win_rate,
               COUNT(*) AS n
        FROM fato_oportunidade
        WHERE data_proposta IS NOT NULL AND COALESCE(resultado, '') != ''
        GROUP BY plano ORDER BY win_rate DESC
    """)
    fig_wr = go.Figure(go.Bar(
        x=wr_plano["plano"], y=wr_plano["win_rate"],
        text=[f"{v:.0%}" for v in wr_plano["win_rate"]],
        textposition="outside",
        marker_color=tons_marrom(len(wr_plano)),
        hovertemplate="<b>%{x}</b><br>Win rate: %{y:.1%}<extra></extra>",
    ))
    fig_wr.update_layout(yaxis_tickformat=".0%",
                         yaxis=dict(range=[0, max(wr_plano["win_rate"]) * 1.3]))
    grafico(fig_wr,
            titulo="Win rate por plano" if not en else "Win rate by plan",
            sub="Ganhos ÷ propostas fechadas, por plano" if not en
            else "Won ÷ closed proposals, by plan")

# ---- Ciclo médio por plano ----
with col2:
    ciclo_plano = consultar("""
        SELECT plano, AVG(ciclo_dias) AS ciclo
        FROM fato_oportunidade
        WHERE resultado='ganho'
        GROUP BY plano ORDER BY ciclo DESC
    """)
    fig_ciclo = go.Figure(go.Bar(
        x=ciclo_plano["plano"], y=ciclo_plano["ciclo"],
        text=[f"{v:.0f}d" for v in ciclo_plano["ciclo"]],
        textposition="outside",
        marker_color=tons_marrom(len(ciclo_plano)),
        hovertemplate=("<b>%{x}</b><br>Ciclo: %{y:.0f} dias<extra></extra>"
                       if not en else
                       "<b>%{x}</b><br>Cycle: %{y:.0f} days<extra></extra>"),
    ))
    fig_ciclo.update_layout(
        yaxis_title="dias" if not en else "days",
        yaxis=dict(range=[0, max(ciclo_plano["ciclo"]) * 1.25]))
    grafico(fig_ciclo,
            titulo="Ciclo médio por plano" if not en
            else "Avg sales cycle by plan",
            sub="Dias do SQL ao fechamento" if not en
            else "Days from SQL to close")

divisor()

# ---- Motivos de perda ----
motivos = consultar("""
    SELECT motivo_perda, COUNT(*) AS n
    FROM fato_oportunidade
    WHERE resultado='perdido' AND motivo_perda IS NOT NULL
    GROUP BY motivo_perda ORDER BY n DESC
""")

fig_motivos = go.Figure(go.Bar(
    y=motivos["motivo_perda"], x=motivos["n"],
    orientation="h",
    text=motivos["n"], textposition="outside",
    marker_color=tons_marrom(len(motivos)),
    hovertemplate=("<b>%{y}</b><br>%{x} negócios perdidos<extra></extra>"
                   if not en else "<b>%{y}</b><br>%{x} lost deals<extra></extra>"),
))
fig_motivos.update_layout(
    yaxis=dict(autorange="reversed"),
    xaxis=dict(visible=False, range=[0, motivos["n"].max() * 1.2]),
    margin=dict(l=10, r=50, t=36, b=10),
)
grafico(fig_motivos,
        titulo="Motivos de perda" if not en else "Loss reasons",
        sub="Onde a venda escapa" if not en else "Where deals slip",
        altura=300)
top_motivo = motivos.iloc[0]
share = top_motivo["n"] / motivos["n"].sum()
insight(
    f"'{top_motivo['motivo_perda']}' responde por {share:.0%} das perdas — "
    f"o maior vazamento é de cadência, não de preço."
    if not en else
    f"'{top_motivo['motivo_perda']}' drives {share:.0%} of losses — "
    f"the biggest leak is cadence, not price.")

divisor()

# ---- Aba: Propostas & Negociações EN ----
st.subheader("Propostas & negociações internacionais" if not en
             else "International proposals & negotiations")
st.caption(
    "Contas internacionais (EUA, Canadá, Portugal…). Proposta e negociação "
    "ficam em inglês, como no atendimento real desses clientes."
    if not en else
    "International accounts (US, Canada, Portugal…). Proposal and negotiation "
    "are in English, as in the real deals with these clients.")

propostas_en = consultar("""
    SELECT p.conta, p.plano, p.preco_usd_mensal,
           p.texto_proposta_en, p.negociacao_en
    FROM fato_proposta_en p
    ORDER BY p.conta
""")

rot_prop = "Proposta (EN)" if not en else "Proposal (EN)"
rot_nego = "Histórico de negociação (EN)" if not en else "Negotiation thread (EN)"
for _, row in propostas_en.head(20).iterrows():
    titulo = f"{row['conta']} — {row['plano']} (US$ {row['preco_usd_mensal']}/mês)"
    with st.expander(titulo):
        st.markdown(f"**{rot_prop}:**")
        st.text(row["texto_proposta_en"])
        st.markdown(f"**{rot_nego}:**")
        st.text(row["negociacao_en"])
