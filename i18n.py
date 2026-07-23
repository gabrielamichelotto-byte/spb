# -*- coding: utf-8 -*-
"""SPB — dicionário PT/EN. TODO texto visível do app passa por t(chave).
Convenção de chaves por página: <pagina>, <pagina>_sub, <pagina>_oquee.
Os textos _oquee vêm do §15 do definicao_spb.md."""
import streamlit as st

TEXTOS = {
    "pt": {
        "oquee_titulo": "O que é isso?",
        "app_nome": "Success Proposal Business",
        # Página 1
        "visao": "Visão executiva de receita",
        "visao_sub": "MRR, ARR, NRR e a ponte do MRR — a receita está crescendo e por quê?",
        "visao_oquee": (
            "Foto da receita recorrente da empresa. **MRR** (Monthly Recurring "
            "Revenue) é a soma das mensalidades; **ARR** é o MRR × 12; **NRR** "
            "(Net Revenue Retention) mostra quanto a base existente cresce ou "
            "encolhe sozinha (upgrades menos cancelamentos). A **ponte do MRR** "
            "decompõe o mês: cliente novo + expansão − contração − churn."),
        # Página 2
        "funil": "Funil & pipeline",
        "funil_sub": "Conversão etapa a etapa, SLA de 1º toque e cobertura vs quota — onde o funil vaza?",
        "funil_oquee": (
            "Acompanha o caminho Lead → MQL → SQL → Demo → Proposta → Ganho. "
            "**SLA** é o prazo acordado do 1º contato (4h úteis); **pipeline "
            "coverage** é quantas vezes a meta do mês está coberta pelos "
            "negócios abertos (alvo ≥ 3×); **aging** aponta negócios parados."),
        # Página 3
        "forecast": "Forecast",
        "forecast_sub": "Commit, best case e pipeline vs quota — vamos bater a meta do mês?",
        "forecast_oquee": (
            "Previsão de fechamento por categoria: **Commit** (≥80% de chance), "
            "**Best case** (50–79%) e **Pipeline** (<50%). A **forecast "
            "accuracy** mede o quanto o commit de cada AE se confirmou."),
        # Página 4
        "negocios": "Negócios & win/loss",
        "negocios_sub": "Por que ganhamos, por que perdemos — e as propostas internacionais em inglês",
        "negocios_oquee": (
            "**Win rate** é a taxa de propostas que viram contrato; o **ciclo "
            "médio** conta os dias do SQL ao fechamento; os **motivos de "
            "perda** mostram onde a venda escapa. A aba EN traz as propostas "
            "e negociações reais (fictícias) das contas internacionais."),
        "plano_acao": "Plano de ação",
        "plano_acao_sub": "Do diagnóstico à jogada: o que fazer com o que perdemos e com o que travou",
        "plano_acao_oquee": (
            "Pega os negócios **perdidos** e o pipeline **parado** e propõe "
            "uma jogada concreta para cada caso — promoção, plano anual, "
            "downgrade temporário, reabordagem no ciclo certo. Cada motivo "
            "de perda tem uma resposta, com uma estimativa do MRR que dá "
            "para recuperar. É onde o dado vira decisão."),
        # Página 5
        "followups": "Follow-ups & cadência",
        "followups_sub": "Toques no ritmo certo: e-mail 5d, WhatsApp 2d, ligação 3d",
        "followups_oquee": (
            "**Cadência** é o ritmo combinado de retorno a cada contato sem "
            "resposta. Após 2 follow-ups sem resposta o negócio é perdido "
            "como 'Sem resposta'. Aqui: vencidos, no prazo e a efetividade "
            "do 1º vs 2º toque."),
        # Página 6
        "referrals": "Referrals",
        "referrals_sub": "Indicações de clientes: o canal que mais converte",
        "referrals_oquee": (
            "**Referral** é o lead indicado por um cliente ativo. Compara a "
            "conversão dele com os demais canais e mostra quem mais indica "
            "e quanto MRR nasce das indicações."),
        # Página 7
        "mercado": "Mercado & tendências",
        "mercado_sub": "Onde a demanda aquece — e se estamos aproveitando",
        "mercado_oquee": (
            "Índices fictícios de demanda por segmento, cruzados com a nossa "
            "conversão: segmento aquecendo onde convertemos pouco = "
            "oportunidade; esfriando onde dependemos = risco."),
        # Página 8
        "outreach": "Outreach semanal",
        "outreach_sub": "A máquina de outbound está alimentando o funil?",
        "outreach_oquee": (
            "Histórico simulado das rodadas semanais de prospecção ativa "
            "(nenhuma rodada real acontece): leads-alvo encontrados, "
            "verificados e aproveitados no funil."),
        # Página 9
        "crm": "CRM (Notion)",
        "crm_sub": "A pipeline viva, cartão a cartão",
        "crm_oquee": (
            "O CRM navegável do projeto fica no Notion: board Kanban por "
            "estágio, contas e follow-ups relacionados. Aqui ficam os links "
            "e o status da última sincronização."),
        # Página 10
        "whatif": "Simulador what-if",
        "whatif_sub": "Qual alavanca move mais a receita?",
        "whatif_oquee": (
            "Mexa nas alavancas (conversão, churn, ticket, volume de leads) "
            "e veja o MRR projetado 12 meses à frente contra o cenário base. "
            "Modelo simplificado e documentado no código."),
        "insights": "Insights",
        "insights_sub": "O que os dados recomendam fazer agora",
        "insights_oquee": (
            "Recomendações calculadas por regra sobre o banco — conversão "
            "por canal, cobertura de pipeline, quedas do funil, negócios "
            "parados, CAC e ROI por canal. Dados virando decisão."),
        # Página 11
        "higiene": "Higiene de CRM",
        "higiene_sub": "Dá pra confiar nos números do CRM?",
        "higiene_oquee": (
            "Saúde dos dados: negócios sem valor ou sem data, contas "
            "duplicadas, leads sem dono, campos faltando. Dor clássica de "
            "RevOps — sem dado limpo, nenhum número acima é confiável."),
    },
    "en": {
        "oquee_titulo": "What is this?",
        "app_nome": "Success Proposal Business",
        "visao": "Executive revenue overview",
        "visao_sub": "MRR, ARR, NRR and the MRR bridge — is revenue growing, and why?",
        "visao_oquee": (
            "A snapshot of recurring revenue. **MRR** is the sum of monthly "
            "subscriptions; **ARR** is MRR × 12; **NRR** shows how much the "
            "existing base grows or shrinks on its own. The **MRR bridge** "
            "breaks the month down: new + expansion − contraction − churn."),
        "funil": "Funnel & pipeline",
        "funil_sub": "Stage-by-stage conversion, first-touch SLA and coverage vs quota",
        "funil_oquee": (
            "Tracks Lead → MQL → SQL → Demo → Proposal → Won. **SLA** is the "
            "agreed first-touch window (4 business hours); **pipeline "
            "coverage** is how many times the monthly quota is covered by "
            "open deals (target ≥ 3×); **aging** flags stalled deals."),
        "forecast": "Forecast",
        "forecast_sub": "Commit, best case and pipeline vs quota — will we hit the month?",
        "forecast_oquee": (
            "Close prediction by category: **Commit** (≥80% likely), **Best "
            "case** (50–79%) and **Pipeline** (<50%). **Forecast accuracy** "
            "measures how much each AE's commit actually landed."),
        "negocios": "Deals & win/loss",
        "negocios_sub": "Why we win, why we lose — plus the international proposals in English",
        "negocios_oquee": (
            "**Win rate** is the share of proposals that become contracts; "
            "**sales cycle** counts days from SQL to close; **loss reasons** "
            "show where deals slip. The EN tab holds the (fictional) "
            "international proposals and negotiation threads."),
        "plano_acao": "Action plan",
        "plano_acao_sub": "From diagnosis to play: what to do with what we lost and what stalled",
        "plano_acao_oquee": (
            "Takes **lost** deals and **stalled** pipeline and proposes a "
            "concrete play for each — promotion, annual plan, temporary "
            "downgrade, re-approach at the right cycle. Every loss reason "
            "gets a response, with an estimate of recoverable MRR. This is "
            "where data turns into a decision."),
        "followups": "Follow-ups & cadence",
        "followups_sub": "Touches on schedule: e-mail 5d, WhatsApp 2d, call 3d",
        "followups_oquee": (
            "**Cadence** is the agreed rhythm for following up unanswered "
            "contacts. After 2 unanswered follow-ups the deal is lost as "
            "'No response'. Here: overdue, on time, and 1st vs 2nd touch "
            "effectiveness."),
        "referrals": "Referrals",
        "referrals_sub": "Customer referrals: the highest-converting channel",
        "referrals_oquee": (
            "A **referral** is a lead introduced by an active customer. "
            "Compares its conversion with other channels and shows top "
            "referrers and the MRR born from referrals."),
        "mercado": "Market & trends",
        "mercado_sub": "Where demand is heating up — and whether we capture it",
        "mercado_oquee": (
            "Fictional demand indexes by segment, crossed with our "
            "conversion: heating segment where we convert little = "
            "opportunity; cooling segment we depend on = risk."),
        "outreach": "Weekly outreach",
        "outreach_sub": "Is the outbound machine feeding the funnel?",
        "outreach_oquee": (
            "Simulated history of weekly prospecting rounds (no real rounds "
            "ever run): target leads found, verified and converted into the "
            "funnel."),
        "crm": "CRM (Notion)",
        "crm_sub": "The living pipeline, card by card",
        "crm_oquee": (
            "The project's browsable CRM lives in Notion: Kanban board by "
            "stage, related accounts and follow-ups. Links and last sync "
            "status live here."),
        "whatif": "What-if simulator",
        "whatif_sub": "Which lever moves revenue the most?",
        "whatif_oquee": (
            "Move the levers (conversion, churn, ticket, lead volume) and "
            "see projected MRR 12 months ahead against the base scenario. "
            "Simplified model, documented in code."),
        "insights": "Insights",
        "insights_sub": "What the data recommends doing now",
        "insights_oquee": (
            "Rule-based recommendations computed from the database — "
            "channel conversion, pipeline coverage, funnel drops, stalled "
            "deals, CAC and ROI per channel. Data turned into decisions."),
        "higiene": "CRM hygiene",
        "higiene_sub": "Can you trust the CRM numbers?",
        "higiene_oquee": (
            "Data health: deals missing value or date, duplicate accounts, "
            "unowned leads, missing fields. Classic RevOps pain — without "
            "clean data, none of the numbers above can be trusted."),
    },
}


def t(chave):
    idioma = st.session_state.get("idioma", "pt")
    return TEXTOS.get(idioma, TEXTOS["pt"]).get(chave, "")
