# -*- coding: utf-8 -*-
"""Visão Executiva de Receita — MRR, ARR, NRR e ponte do MRR."""
import streamlit as st
import plotly.graph_objects as go
from paginas_lib import (exigir_login, preparar_pagina, kpi_cards, divisor,
                         consultar, grafico, insight, fmt_brl, fmt_pct,
                         fmt_int, ESPRESSO, BOM, RUIM, CARAMELO, MARROM_SUAVE)
from i18n import t

exigir_login()
preparar_pagina("visao")

en = t("visao") == "Executive revenue overview"

# ---- dados ----
# Janela oficial do negócio: jan/2025-jun/2026 (18 meses, definicao_spb.md).
# gerar_dados.py cria ~2023-2024 só como lastro pra clientes que ja existiam
# no inicio da janela — nao aparece na Visao Executiva pra nao confundir.
mrr_mensal = consultar("""
    SELECT ano_mes,
           SUM(CASE WHEN situacao!='churn' THEN mrr_brl ELSE 0 END) AS mrr
    FROM fato_mrr_mensal
    WHERE ano_mes >= '2025-01'
    GROUP BY ano_mes ORDER BY ano_mes
""")

# ponte: variação real de MRR por evento (fato_mrr_mensal guarda o valor final
# do mês, não a variação — churn some com o delta). O negócio simulado não gera
# downgrade, só churn/início/upgrade — sem "contração".
ponte = consultar("""
    SELECT strftime('%Y-%m', data) AS ano_mes,
           SUM(CASE WHEN tipo='inicio' THEN mrr_delta_brl ELSE 0 END) AS novo,
           SUM(CASE WHEN tipo='upgrade' THEN mrr_delta_brl ELSE 0 END) AS expansao,
           SUM(CASE WHEN tipo='churn' THEN mrr_delta_brl ELSE 0 END) AS churn
    FROM eventos_clientes
    WHERE strftime('%Y-%m', data) >= '2025-01'
    GROUP BY ano_mes ORDER BY ano_mes
""")

clientes_ativos = consultar(
    "SELECT COUNT(*) v FROM clientes WHERE status='ativo'"
).iloc[0, 0]

# MRR atual e anterior
mrr_atual = mrr_mensal.iloc[-1]["mrr"]
mrr_anterior = mrr_mensal.iloc[-2]["mrr"] if len(mrr_mensal) > 1 else mrr_atual
delta_mrr = (mrr_atual - mrr_anterior) / mrr_anterior if mrr_anterior else 0
arr = mrr_atual * 12

# NRR (base existente: expansao + churn (ja negativo) sobre MRR inicial do mes)
ult = ponte.iloc[-1]
base_inicio = mrr_anterior
nrr = (base_inicio + ult["expansao"] + ult["churn"]) / base_inicio \
    if base_inicio else 1

# ---- KPIs ----
delta_txt = (f"{'+' if delta_mrr >= 0 else ''}{delta_mrr:.1%} "
             + ("vs prev. month" if en else "vs mês anterior"))
kpi_cards([
    ("MRR", fmt_brl(mrr_atual), delta_txt, delta_mrr >= 0,
     "Monthly Recurring Revenue — a soma das mensalidades ativas."
     if not en else "Monthly Recurring Revenue — sum of active subscriptions."),
    ("ARR", fmt_brl(arr), None, None,
     "Annual Recurring Revenue — o MRR multiplicado por 12."
     if not en else "Annual Recurring Revenue — MRR times 12."),
    ("NRR", fmt_pct(nrr, 1),
     "net retention" if en else "retenção líquida", nrr >= 1,
     "Net Revenue Retention — quanto a base atual cresce ou encolhe "
     "sozinha (expansão menos churn), sem contar clientes novos."
     if not en else "Net Revenue Retention — how the existing base grows "
     "or shrinks on its own (expansion minus churn), excluding new logos."),
    ("Clientes ativos" if not en else "Active customers",
     fmt_int(clientes_ativos), None, None,
     "Contas pagantes hoje, sem contar as que cancelaram."
     if not en else "Paying accounts today, excluding churned ones."),
])

divisor()

# ---- Gráfico: evolução do MRR ----
col1, col2 = st.columns(2)

with col1:
    fig_mrr = go.Figure()
    fig_mrr.add_trace(go.Scatter(
        x=mrr_mensal["ano_mes"], y=mrr_mensal["mrr"],
        mode="lines+markers", name="MRR",
        line=dict(width=2.5, color=CARAMELO),
        marker=dict(size=5, color=ESPRESSO),
        hovertemplate=("<b>%{x}</b><br>MRR: R$ %{y:,.0f}<extra></extra>"
                       if not en else
                       "<b>%{x}</b><br>MRR: R$ %{y:,.0f}<extra></extra>"),
    ))
    fig_mrr.update_layout(yaxis_tickprefix="R$ ")
    grafico(fig_mrr,
            titulo="MRR mensal" if not en else "Monthly MRR",
            sub="Evolução nos 18 meses" if not en else "18-month trend")
    cresc = (mrr_mensal.iloc[-1]["mrr"] / mrr_mensal.iloc[0]["mrr"] - 1)
    insight(
        f"O MRR saiu de {fmt_brl(mrr_mensal.iloc[0]['mrr'])} para "
        f"{fmt_brl(mrr_mensal.iloc[-1]['mrr'])} em 18 meses — alta de "
        f"{cresc:.0%}, crescimento consistente mês a mês."
        if not en else
        f"MRR grew from {fmt_brl(mrr_mensal.iloc[0]['mrr'])} to "
        f"{fmt_brl(mrr_mensal.iloc[-1]['mrr'])} in 18 months — up "
        f"{cresc:.0%}, steady month over month.")

# ---- Gráfico: ponte do MRR (waterfall do último mês) ----
with col2:
    p = ponte.iloc[-1]
    mes_label = p["ano_mes"]
    # o cenário não modela downgrade (contração), só entrada, expansão e
    # churn — a ponte mostra as três categorias que existem de fato.
    cats = (["Novo", "Expansão", "Churn"] if not en
            else ["New", "Expansion", "Churn"])
    vals = [p["novo"], p["expansao"], -abs(p["churn"])]
    # rótulos calculados em Python (texttemplate do plotly.js rejeitava "+,.0f")
    labels = [f"{'+' if v >= 0 else '-'}R$ {abs(v):,.0f}".replace(",", ".")
              for v in vals]

    # cores da marca: entradas em caramelo, churn (saída) em espresso escuro
    fig_ponte = go.Figure(go.Waterfall(
        x=cats, y=vals,
        connector=dict(line=dict(color=MARROM_SUAVE, width=1)),
        totals=dict(marker=dict(color=MARROM_SUAVE)),
        increasing=dict(marker=dict(color=CARAMELO)),
        decreasing=dict(marker=dict(color=ESPRESSO)),
        text=labels,
        textposition="outside",
        hovertext=labels,
        hovertemplate="<b>%{x}</b><br>%{hovertext}<extra></extra>",
    ))
    fig_ponte.update_layout(showlegend=False, margin=dict(t=48))
    grafico(fig_ponte,
            titulo="Ponte do MRR" if not en else "MRR bridge",
            sub=(f"Referente a {mes_label}" if not en
                 else f"For {mes_label}"))
    liq = p["novo"] + p["expansao"] - abs(p["churn"])
    insight(
        f"Em {mes_label}, entraram {fmt_brl(p['novo'])} de clientes novos e "
        f"{fmt_brl(p['expansao'])} de expansão; o churn levou "
        f"{fmt_brl(abs(p['churn']))}. Saldo líquido de {fmt_brl(liq)} no mês."
        if not en else
        f"In {mes_label}, {fmt_brl(p['novo'])} came from new customers and "
        f"{fmt_brl(p['expansao'])} from expansion; churn took "
        f"{fmt_brl(abs(p['churn']))}. Net {fmt_brl(liq)} for the month.")

divisor()

# ---- Tabela: MRR por evento nos últimos 6 meses ----
st.markdown(
    f"<h3 class='spb-chart-titulo'>"
    f"{'Movimento do MRR mês a mês' if not en else 'MRR movement month by month'}"
    f"</h3><p class='spb-chart-sub'>"
    f"{'Quanto cada mês ganhou de clientes novos e expansão, e quanto perdeu de churn (valores em R$)' if not en else 'How much each month gained from new customers and expansion, and lost to churn (in R$)'}"
    f"</p>", unsafe_allow_html=True)
ultimos = ponte.tail(6).copy()
ultimos.columns = (
    ["Mês", "Novo (R$)", "Expansão (R$)", "Churn (R$)"] if not en
    else ["Month", "New (R$)", "Expansion (R$)", "Churn (R$)"])
st.dataframe(ultimos, use_container_width=True, hide_index=True)
insight(
    "Todo mês entra bem mais MRR novo do que sai por churn — o negócio "
    "cresce de forma saudável, sem depender de um mês pontual."
    if not en else
    "Every month brings far more new MRR than it loses to churn — healthy "
    "growth, not reliant on any single month.")
