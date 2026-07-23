# -*- coding: utf-8 -*-
"""Plano de Ação — win-back de perdidos e destravamento do pipeline parado.
Regras de negócio simples sobre o motivo de perda / estágio parado geram a
jogada recomendada e a estimativa de MRR recuperável."""
import streamlit as st
import pandas as pd

from paginas_lib import (exigir_login, preparar_pagina, kpi_cards, divisor,
                         consultar, insight, fmt_brl, fmt_int, ESPRESSO,
                         CARAMELO, MARROM_SUAVE, GRADE)
from i18n import t

exigir_login()
preparar_pagina("plano_acao")

en = t("plano_acao") == "Action plan"

# ---- Playbook: por motivo de perda, a jogada + chance de recuperar ----
# (chance usada só para estimar MRR recuperável; valores conservadores)
PLAYBOOK = {
    "Preço": (0.35,
              "Promoção: plano anual com 20% de desconto ou 2 meses grátis; "
              "se ainda não couber, downgrade temporário para um plano menor "
              "e upgrade quando o valor aparecer.",
              "Promotion: annual plan at 20% off or 2 months free; if it "
              "still doesn't fit, temporary downgrade to a smaller plan and "
              "upgrade once value shows."),
    "Sem orçamento": (0.20,
              "Reabordar no próximo ciclo orçamentário; oferecer o Starter "
              "como porta de entrada, com caminho de upgrade combinado.",
              "Re-approach next budget cycle; offer Starter as an entry "
              "point with an agreed upgrade path."),
    "Timing (adiou o projeto)": (0.30,
              "Reagendar toque em 60–90 dias e manter nutrição leve, para "
              "estar presente quando o projeto voltar à mesa.",
              "Schedule a touch in 60–90 days and keep light nurturing, to "
              "be there when the project comes back."),
    "Sem resposta": (0.25,
              "Trocar o canal da cadência (e-mail ↔ ligação) e reduzir o "
              "pedido do primeiro toque para reabrir a conversa.",
              "Switch the cadence channel (email ↔ call) and lower the "
              "first-touch ask to reopen the conversation."),
    "Ficou com concorrente": (0.10,
              "Win-back em ~6 meses com prova de valor e condição de "
              "migração; mapear o gap que fez perder.",
              "Win-back in ~6 months with proof of value and a migration "
              "offer; map the gap that lost the deal."),
    "Escolheu solução interna": (0.08,
              "Nutrição longa; reabordar quando a solução interna deixar de "
              "escalar (gatilho de crescimento do time).",
              "Long nurturing; re-approach when the in-house tool stops "
              "scaling (team-growth trigger)."),
}

# ---- Dados ----
perdidos = consultar("""
    SELECT conta, plano, pais, mrr_brl, motivo_perda, data_fechamento
    FROM fato_oportunidade
    WHERE resultado='perdido' AND motivo_perda IS NOT NULL
""")
parados = consultar("""
    SELECT conta, plano, pais, mrr_brl, estagio, dias_parada
    FROM fato_oportunidade
    WHERE COALESCE(resultado,'')='' AND dias_parada >= 14 AND mrr_brl IS NOT NULL
    ORDER BY mrr_brl DESC
""")

perdidos["chance"] = perdidos["motivo_perda"].map(
    lambda m: PLAYBOOK.get(m, (0.15, "", ""))[0])
perdidos["recuperavel"] = perdidos["mrr_brl"] * perdidos["chance"]

mrr_perdido = perdidos["mrr_brl"].sum()
mrr_recuperavel = perdidos["recuperavel"].sum()
valor_parado = parados["mrr_brl"].sum()

# ---- KPIs ----
kpi_cards([
    ("MRR perdido" if not en else "Lost MRR", fmt_brl(mrr_perdido), None, None,
     "Soma do MRR dos negócios marcados como perdidos."
     if not en else "Sum of MRR from deals marked as lost."),
    ("MRR recuperável" if not en else "Recoverable MRR",
     fmt_brl(mrr_recuperavel), None, True,
     "Estimativa conservadora: MRR perdido ponderado pela chance de "
     "recuperar de cada motivo."
     if not en else "Conservative estimate: lost MRR weighted by each "
     "reason's recovery chance."),
    ("Negócios perdidos" if not en else "Lost deals",
     fmt_int(len(perdidos)), None, None,
     "Quantidade de oportunidades perdidas no período."
     if not en else "Number of lost opportunities in the period."),
    ("Pipeline parado" if not en else "Stalled pipeline",
     fmt_brl(valor_parado), f"{len(parados)} " + ("negócios" if not en
     else "deals"), False,
     "MRR de negócios abertos sem movimento há 14 dias ou mais."
     if not en else "MRR from open deals with no activity for 14+ days."),
])

insight(
    f"Dos {fmt_brl(mrr_perdido)} de MRR perdido, cerca de "
    f"{fmt_brl(mrr_recuperavel)} são recuperáveis com a jogada certa por "
    f"motivo — sem contar o pipeline parado, que só precisa de próximo passo."
    if not en else
    f"Of the {fmt_brl(mrr_perdido)} in lost MRR, about "
    f"{fmt_brl(mrr_recuperavel)} is recoverable with the right play per "
    f"reason — not counting stalled pipeline, which just needs a next step.")

divisor()

# ---- Win-back por motivo ----
st.markdown(
    f"<h3 class='spb-chart-titulo'>"
    f"{'Win-back dos perdidos' if not en else 'Win-back of lost deals'}"
    f"</h3><p class='spb-chart-sub'>"
    f"{'Uma jogada por motivo, com as contas de maior MRR primeiro' if not en else 'One play per reason, highest-MRR accounts first'}"
    f"</p>", unsafe_allow_html=True)

# ordena motivos pelo MRR recuperável
ordem = (perdidos.groupby("motivo_perda")["recuperavel"].sum()
         .sort_values(ascending=False).index)

for motivo in ordem:
    grupo = perdidos[perdidos["motivo_perda"] == motivo] \
        .sort_values("mrr_brl", ascending=False)
    chance, acao_pt, acao_en = PLAYBOOK.get(motivo, (0.15, "", ""))
    acao = acao_en if en else acao_pt
    rec = grupo["recuperavel"].sum()
    n = len(grupo)
    with st.expander(f"{motivo}  ·  {n} " +
                     ("negócios" if not en else "deals") +
                     f"  ·  ~{fmt_brl(rec)} " +
                     ("recuperável" if not en else "recoverable")):
        st.markdown(
            f"<div style='color:{ESPRESSO};font-size:.92rem;margin-bottom:.6rem'>"
            f"<b style='color:{CARAMELO}'>Jogada · </b>{acao}</div>",
            unsafe_allow_html=True)
        top = grupo.head(6)[["conta", "plano", "pais", "mrr_brl"]].copy()
        top.columns = (["Conta", "Plano", "País", "MRR"] if not en
                       else ["Account", "Plan", "Country", "MRR"])
        top["MRR"] = top["MRR"].map(fmt_brl)
        st.dataframe(top, use_container_width=True, hide_index=True)

divisor()

# ---- Acelerar conversão (ofertas de fechamento no 1º contato) ----
st.markdown(
    f"<h3 class='spb-chart-titulo'>"
    f"{'Acelerar a conversão' if not en else 'Accelerate conversion'}"
    f"</h3><p class='spb-chart-sub'>"
    f"{'Ofertas de fechamento para quem está em Demo ou Proposta agora' if not en else 'Closing offers for deals in Demo or Proposal right now'}"
    f"</p>", unsafe_allow_html=True)

# as 3 jogadas de fechamento (parametrizáveis pela liderança comercial)
OFERTAS = [
    ("Fechamento imediato" if not en else "Sign now",
     "10% de desconto no primeiro ano para quem assinar em até 7 dias."
     if not en else
     "10% off the first year for signing within 7 days.",
     "Preço" if not en else "Price"),
    ("Prazo estendido" if not en else "Extended term",
     "Fechou no ato, ganha +30 dias de uso ou 2 meses grátis no plano anual."
     if not en else
     "Sign on the spot and get +30 days of use or 2 months free on annual.",
     "Timing"),
    ("Premium turbinado" if not en else "Premium boost",
     "No plano Business, onboarding dedicado e integração assistida sem custo."
     if not en else
     "On the Business plan, dedicated onboarding and assisted integration "
     "at no cost.",
     "Upsell"),
]
cols = st.columns(3)
for col, (nome, desc, tag) in zip(cols, OFERTAS):
    with col:
        st.markdown(
            f"<div style='background:#FFFDF9;border:1px solid {GRADE};"
            f"border-radius:12px;padding:14px 16px;height:100%'>"
            f"<div style='color:{CARAMELO};font-size:.72rem;font-weight:600;"
            f"text-transform:uppercase;letter-spacing:.06em'>{tag}</div>"
            f"<div style='color:{ESPRESSO};font-weight:600;font-size:1.02rem;"
            f"margin:.2rem 0 .4rem'>{nome}</div>"
            f"<div style='color:{MARROM_SUAVE};font-size:.86rem;"
            f"line-height:1.45'>{desc}</div></div>", unsafe_allow_html=True)

# candidatos: negócios abertos em Demo/Proposta, com a oferta sugerida
candidatos = consultar("""
    SELECT conta, estagio, plano, mrr_brl
    FROM fato_oportunidade
    WHERE COALESCE(resultado,'')='' AND estagio IN ('demo','proposta')
      AND mrr_brl IS NOT NULL
    ORDER BY mrr_brl DESC
""")


def sugerir_oferta(row):
    if row["plano"] in ("Starter", "Pro"):
        base = ("Upgrade para Business com premium turbinado"
                if not en else "Upgrade to Business with premium boost")
    else:
        base = ("Premium turbinado incluso" if not en
                else "Premium boost included")
    if row["estagio"] == "proposta":
        return (("Fechamento imediato (10% off) + " if not en
                 else "Sign-now (10% off) + ") + base)
    return (("Prazo estendido + " if not en else "Extended term + ") + base)


if len(candidatos):
    candidatos["oferta"] = candidatos.apply(sugerir_oferta, axis=1)
    candidatos["estagio"] = candidatos["estagio"].str.capitalize()
    tab_conv = candidatos.head(10)[["conta", "estagio", "plano",
                                    "mrr_brl", "oferta"]].copy()
    tab_conv["mrr_brl"] = tab_conv["mrr_brl"].map(fmt_brl)
    tab_conv.columns = (["Conta", "Estágio", "Plano", "MRR", "Oferta sugerida"]
                        if not en else
                        ["Account", "Stage", "Plan", "MRR", "Suggested offer"])
    st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
    st.dataframe(tab_conv, use_container_width=True, hide_index=True)

insight(
    "Desconto e prazo movem quem trava por preço e por timing — os dois "
    "maiores motivos de perda. O upsell premium protege a margem de quem já "
    "decidiu, empurrando para o plano de maior valor."
    if not en else
    "Discount and term move deals stuck on price and timing — the two top "
    "loss reasons. The premium upsell protects margin on decided deals by "
    "pushing them to the higher-value plan.")

divisor()

# ---- Pipeline parado ----
st.markdown(
    f"<h3 class='spb-chart-titulo'>"
    f"{'Destravar o pipeline parado' if not en else 'Unblock stalled pipeline'}"
    f"</h3><p class='spb-chart-sub'>"
    f"{'Negócios abertos sem movimento há 14+ dias — próximo passo por estágio' if not en else 'Open deals with no activity for 14+ days — next step by stage'}"
    f"</p>", unsafe_allow_html=True)

# um toque só por fase — o objetivo é fechar rápido, não acumular follow-up
PROX_PASSO = {
    "lead": ("Retomar contato — requalificar em 1 toque; se não avançar, "
             "descartar e liberar o foco.",
             "Re-engage — requalify in one touch; if it doesn't move, drop "
             "it and free up focus."),
    "mql": ("Retomar contato — marcar a call de descoberta ainda esta semana.",
            "Re-engage — book the discovery call this week."),
    "sql": ("Retomar contato — agendar a demo com data e decisor na sala.",
            "Re-engage — schedule the demo with a date and the decision-maker."),
    "demo": ("Retomar contato — enviar a proposta no mesmo dia, validade curta.",
             "Re-engage — send the proposal same day, short expiry."),
    "proposta": ("Retomar contato — oferta de fechamento no ato para decidir "
                 "agora, sem novo follow-up.",
                 "Re-engage — sign-now offer to decide today, no further "
                 "follow-up."),
}
parados = parados.copy()
parados["proximo_passo"] = parados["estagio"].map(
    lambda e: (PROX_PASSO.get(e, ("Retomar contato — retomar a conversa.",
                                  "Re-engage — restart the conversation."))
               [1 if en else 0]))
parados["estagio"] = parados["estagio"].str.capitalize()
tabela = parados.head(12)[["conta", "estagio", "mrr_brl", "dias_parada",
                           "proximo_passo"]].copy()
tabela["mrr_brl"] = tabela["mrr_brl"].map(fmt_brl)
tabela.columns = (["Conta", "Estágio", "MRR", "Dias parado", "Próximo passo"]
                  if not en else
                  ["Account", "Stage", "MRR", "Days idle", "Next step"])
st.dataframe(tabela, use_container_width=True, hide_index=True)

insight(
    "Um toque por fase, orientado a fechar — não a nutrir. Negócios em "
    "Proposta e Demo são os mais quentes: oferta com prazo curto para "
    "decidir agora, sem alongar a cadência."
    if not en else
    "One touch per stage, aimed at closing — not nurturing. Proposal and "
    "Demo deals are the hottest: short-deadline offer to decide now, "
    "without stretching the cadence.")
