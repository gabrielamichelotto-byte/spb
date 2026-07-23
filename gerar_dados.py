# -*- coding: utf-8 -*-
"""
SPB — Geração de dados fictícios (Etapa 1).
Fonte da verdade: definicao_spb.md. Nenhum número fora de lá.
Seed fixo — rodar 2x gera arquivos idênticos.
Construção "de trás pra frente": a curva de MRR alvo define quantos ganhos
cada mês precisa; o funil é construído atrás de cada ganho, e cohorts de
perdedores completam as taxas de conversão alvo.
"""
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

SEED = 42
BASE = Path(__file__).parent
DADOS = BASE / "dados"
CAMBIO = 5.00
HOJE_SIMULADO = datetime(2026, 6, 30)

# ---------------- §2 Planos ----------------
PLANOS = {"Starter": (297, 59), "Pro": (790, 159), "Business": (1990, 399)}
MIX_PLANOS = [("Starter", 0.50), ("Pro", 0.35), ("Business", 0.15)]
CICLO_DIAS = {"Starter": (15, 25), "Pro": (25, 35), "Business": (35, 45)}

# ---------------- §4 Time ----------------
SDRS = ["Ana Costa", "Bruno Lima", "Carla Nunes", "Diego Rocha"]
AES_BR = ["Elisa Prado", "Felipe Souza"]
AE_INTL = "Marina Torres"

# ---------------- §7 Canais ----------------
CANAIS = {  # canal: (share, multiplicador)
    "inbound": (0.40, 1.3), "outbound": (0.35, 0.6),
    "parceiros": (0.15, 1.0), "referral": (0.10, 2.0),
}
# Taxas por etapa (alvo §7)
TX = {"lead_mql": 0.45, "mql_sql": 0.50, "sql_demo": 0.65,
      "demo_prop": 0.70, "win": 0.40}

# ---------------- §3 Internacional ----------------
PAISES_INTL = [("EUA", 0.50), ("Canadá", 0.20), ("Portugal", 0.15), ("México", 0.15)]
SHARE_INTL = 0.40

# ---------------- §9 Tabelas fixas ----------------
MOTIVOS_PERDA = ["Preço", "Ficou com concorrente", "Sem resposta",
                 "Timing (adiou o projeto)", "Sem orçamento",
                 "Escolheu solução interna"]
MOTIVOS_CHURN = ["Custo/corte de orçamento", "Baixo uso/adoção",
                 "Fechou a empresa", "Migrou pra concorrente",
                 "Consolidação de ferramentas"]
SEGMENTOS = ["Agências de marketing", "Consultorias", "Distribuidoras B2B",
             "Escolas/edtechs locais", "Clínicas e serviços de saúde",
             "Imobiliárias", "Software houses", "E-commerces B2B"]

# Sub-canais por canal (§7 — share dentro do canal)
SUBCANAIS = {
    "inbound": [("Site/Blog", 0.45), ("Google Ads", 0.35),
                ("LinkedIn orgânico", 0.20)],
    "outbound": [("E-mail frio", 0.55), ("LinkedIn (social selling)", 0.30),
                 ("Ligação fria", 0.15)],
    "parceiros": [("Agência parceira", 0.45), ("Eventos/feiras", 0.35),
                  ("Comunidades", 0.20)],
    "referral": [("Indicação de cliente", 0.80),
                 ("Indicação de parceiro", 0.20)],
}

# Sazonalidade §8 (mês → fator)
SAZONAL = {12: 0.7, 1: 0.7, 3: 1.2, 4: 1.2, 5: 1.2, 8: 1.2, 9: 1.2, 10: 1.2}

# Nomes fictícios de empresa (prefixo por segmento + sufixo) — nunca reais
PREFIXOS = {
    "Agências de marketing": ["Aurora", "Vetor", "Lumen", "Faro", "Órbita", "Prisma"],
    "Consultorias": ["Nexo", "Alicerce", "Corte", "Marco", "Ápice", "Trilho"],
    "Distribuidoras B2B": ["Rota", "Cargo", "Eixo", "Ponte", "Fluxo", "Vasta"],
    "Escolas/edtechs locais": ["Saber", "Ateliê", "Fábrica", "Trama", "Nível", "Passo"],
    "Clínicas e serviços de saúde": ["Vida", "Pleno", "Cuidar", "Raiz", "Sol", "Âmbar"],
    "Imobiliárias": ["Lar", "Praça", "Solar", "Quadra", "Terreno", "Fachada"],
    "Software houses": ["Bit", "Loop", "Stack", "Forge", "Pixel", "Kernel"],
    "E-commerces B2B": ["Cesta", "Malha", "Vitrine", "Estoque", "Pacote", "Frete"],
}
SUFIXOS_BR = ["Digital", "Group", "Brasil", "& Cia", "Hub", "Prime", "Studio", "Pro"]
SUFIXOS_EN = ["Co.", "Inc.", "Labs", "Partners", "Group", "Ventures", "Solutions", "Collective"]

# §10 Objeções × respostas (EN). 3 prontas; 2 são TAREFA G4 DA GABRIELA —
# até ela entregar, usamos só as 3 prontas (o gerador sorteia destas).
OBJECOES = [
    ("Honestly, the price is above what we budgeted for this quarter.",
     "Totally understand. Two options: the annual plan brings the monthly cost "
     "down 20%, or we can start on a lower tier and upgrade once you see the "
     "pipeline impact. Which one works better for your budget cycle?"),
    ("How does SPB compare to the other CRM we're evaluating?",
     "Great question. Where SPB stands out is proposal generation and cadence "
     "automation built for small B2B teams — most alternatives charge those as "
     "add-ons. Happy to walk through a side-by-side on your exact use case."),
    ("We don't really have time to migrate our data right now.",
     "That's the most common concern we hear. On the Business plan, assisted "
     "migration is included — our team imports your contacts and open deals "
     "within one week, with zero downtime on your side."),
    # TODO G4 (Gabriela): "We need a longer trial" e "Can you do quarterly billing?"
]

random.seed(SEED)
_rng = random.Random(SEED)


# ---------------- Helpers de horário útil (8h–18h, seg–sex) ----------------
def eh_dia_util(dt):
    return dt.weekday() < 5


def proximo_inicio_util(dt):
    while True:
        if not eh_dia_util(dt):
            dt = datetime(dt.year, dt.month, dt.day, 8) + timedelta(days=1)
            continue
        if dt.hour < 8:
            return dt.replace(hour=8, minute=0)
        if dt.hour >= 18:
            dt = datetime(dt.year, dt.month, dt.day, 8) + timedelta(days=1)
            continue
        return dt


def add_horas_uteis(dt, horas):
    """Soma horas úteis (janela 8–18, seg–sex) a um timestamp."""
    dt = proximo_inicio_util(dt)
    restante = horas
    while restante > 0:
        fim_dia = dt.replace(hour=18, minute=0)
        disponivel = (fim_dia - dt).total_seconds() / 3600
        if restante <= disponivel:
            return dt + timedelta(hours=restante)
        restante -= disponivel
        dt = proximo_inicio_util(dt.replace(hour=18, minute=1))
    return dt


def horas_uteis_entre(a, b):
    """Horas úteis entre dois timestamps (aprox. por passos de 15 min)."""
    if b <= a:
        return 0.0
    total, passo = 0.0, timedelta(minutes=15)
    cur = a
    while cur < b:
        if eh_dia_util(cur) and 8 <= cur.hour < 18:
            total += 0.25
        cur += passo
    return total


def dia_aleatorio_util(ano, mes):
    while True:
        d = datetime(ano, mes, _rng.randint(1, 28), _rng.randint(8, 17),
                     _rng.choice([0, 15, 30, 45]))
        if eh_dia_util(d):
            return d


def escolher(pares):
    r, acc = _rng.random(), 0.0
    for item, p in pares:
        acc += p
        if r <= acc:
            return item
    return pares[-1][0]


# ---------------- Geradores de entidades ----------------
_contas_usadas = set()


def nome_conta(segmento, internacional):
    for _ in range(200):
        pref = _rng.choice(PREFIXOS[segmento])
        suf = _rng.choice(SUFIXOS_EN if internacional else SUFIXOS_BR)
        nome = f"{pref} {suf}"
        if nome not in _contas_usadas:
            _contas_usadas.add(nome)
            return nome
    n = f"{pref} {suf} {len(_contas_usadas)}"
    _contas_usadas.add(n)
    return n


def sortear_pais():
    if _rng.random() < SHARE_INTL:
        return escolher(PAISES_INTL), "USD"
    return "Brasil", "BRL"


def sortear_canal_lead():
    return escolher([(c, s) for c, (s, _) in CANAIS.items()])


_ganhos_canal = {c: 0 for c in CANAIS}


def sortear_canal_ganho():
    """Determinístico (maior déficit vs proporção esperada) — garante a
    ordem de conversão por canal exigida pela auditoria."""
    total = sum(s * m for s, m in CANAIS.values())
    n = sum(_ganhos_canal.values()) + 1
    deficits = {c: (s * m / total) * n - _ganhos_canal[c]
                for c, (s, m) in CANAIS.items()}
    canal = max(deficits, key=deficits.get)
    _ganhos_canal[canal] += 1
    return canal


class Contadores:
    lead = opp = cli = fu = ref = prop = ev = 0


CT = Contadores()
leads, opps, clientes, eventos, followups, referrals, propostas = \
    [], [], [], [], [], [], []


def criar_lead(data, canal, pais, moeda, segmento, estagio_final,
               ts_mql=None, ts_sql=None):
    CT.lead += 1
    lead_id = f"L-{CT.lead:05d}"
    dentro_sla = _rng.random() < 0.88  # alvo ≥85%
    delta = _rng.uniform(0.5, 3.8) if dentro_sla else _rng.uniform(4.5, 20)
    ts_toque = add_horas_uteis(data, delta)
    leads.append({
        "lead_id": lead_id, "data_criacao": data, "canal": canal,
        "subcanal": escolher(SUBCANAIS[canal]),
        "segmento": segmento, "pais": pais,
        "sdr": _rng.choice(SDRS), "score": None,  # score depois, por estágio
        "ts_primeiro_toque": ts_toque, "ts_mql": ts_mql, "ts_sql": ts_sql,
        "estagio_final": estagio_final, "dirty_reason": "",
    })
    return lead_id


def score_por_estagio(estagio):
    return {"lead": _rng.randint(10, 39), "mql": _rng.randint(40, 59),
            "sql": _rng.randint(60, 95)}[estagio]


def criar_opp(lead_id, data_sql, plano, pais, moeda, segmento, resultado,
              estagio, data_demo=None, data_proposta=None,
              data_fechamento=None, motivo=None, forecast="",
              data_prevista=None, mrr_override=None):
    CT.opp += 1
    opp_id = f"O-{CT.opp:04d}"
    intl = pais != "Brasil"
    preco_brl, preco_usd = PLANOS[plano]
    mrr = mrr_override if mrr_override is not None else \
        (preco_usd if intl else preco_brl)
    mrr_brl = round(mrr * CAMBIO, 2) if intl else mrr
    ae = AE_INTL if (intl and _rng.random() < 0.80) else _rng.choice(
        AES_BR + ([AE_INTL] if not intl else []))
    opps.append({
        "opp_id": opp_id, "lead_id": lead_id,
        "conta": nome_conta(segmento, intl), "segmento": segmento,
        "pais": pais, "moeda": moeda, "ae": ae, "plano": plano,
        "mrr_valor": mrr, "mrr_brl": mrr_brl,
        "ciclo_faturamento": "anual" if _rng.random() < 0.30 else "mensal",
        "estagio": estagio, "categoria_forecast": forecast,
        "data_criacao": data_sql, "data_demo": data_demo,
        "data_proposta": data_proposta, "data_fechamento": data_fechamento,
        "data_prevista_fechamento": data_prevista,
        "resultado": resultado, "motivo_perda": motivo or "",
        "dirty_reason": "",
    })
    return opps[-1]


def criar_cliente(opp):
    CT.cli += 1
    cid = f"C-{CT.cli:04d}"
    clientes.append({
        "cliente_id": cid, "opp_id": opp["opp_id"], "conta": opp["conta"],
        "segmento": opp["segmento"], "pais": opp["pais"],
        "moeda": opp["moeda"], "plano": opp["plano"],
        "mrr_valor": opp["mrr_valor"], "mrr_brl": opp["mrr_brl"],
        "data_inicio": opp["data_fechamento"], "status": "ativo",
    })
    registrar_evento(cid, opp["data_fechamento"], "inicio", opp["plano"],
                     opp["mrr_brl"], "")
    return clientes[-1]


def registrar_evento(cliente_id, data, tipo, plano_novo, delta, motivo):
    CT.ev += 1
    eventos.append({"evento_id": f"E-{CT.ev:05d}", "cliente_id": cliente_id,
                    "data": data, "tipo": tipo, "plano_novo": plano_novo,
                    "mrr_delta_brl": round(delta, 2), "motivo": motivo})


# ---------------- Funil de trás pra frente ----------------
def construir_jornada_ganha(data_fechamento, plano):
    """Datas coerentes: lead → ... → fechamento (ciclo por plano §8)."""
    ciclo = _rng.randint(*CICLO_DIAS[plano])
    data_sql = data_fechamento - timedelta(days=ciclo)
    data_demo = data_sql + timedelta(days=_rng.randint(2, max(3, ciclo // 3)))
    data_proposta = data_demo + timedelta(
        days=_rng.randint(2, max(3, ciclo // 3)))
    if data_proposta >= data_fechamento:
        data_proposta = data_fechamento - timedelta(days=1)
    if data_demo >= data_proposta:
        data_demo = data_proposta - timedelta(days=1)
    data_lead = data_sql - timedelta(days=_rng.randint(7, 20))
    ts_mql = data_lead + timedelta(days=_rng.randint(1, 4))
    return data_lead, ts_mql, data_sql, data_demo, data_proposta


def gerar_cohort(ano, mes, n_ganhos, aberto=False):
    """Gera os ganhos do mês + perdedores para fechar as taxas §7.
    Se aberto=True, gera pipeline aberto em vez de ganhos."""
    novos = []
    # Totais do funil derivados dos ganhos (ceil implícito via round)
    n_prop = max(n_ganhos, round(n_ganhos / TX["win"]))
    n_demo = round(n_prop / TX["demo_prop"])
    n_sql = round(n_demo / TX["sql_demo"])
    n_mql = round(n_sql / TX["mql_sql"])
    n_lead = round(n_mql / TX["lead_mql"])

    for i in range(n_lead):
        pais, moeda = sortear_pais()
        segmento = _rng.choice(SEGMENTOS)
        if i < n_ganhos:            # GANHO (ou aberto)
            canal = sortear_canal_ganho()
            plano = escolher(MIX_PLANOS)
            fech = dia_aleatorio_util(ano, mes)
            dl, tmql, dsql, ddemo, dprop = construir_jornada_ganha(fech, plano)
            lid = criar_lead(dl, canal, pais, moeda, segmento, "sql",
                             ts_mql=tmql, ts_sql=dsql)
            if aberto:
                estagio = _rng.choice(["sql", "demo", "proposta", "proposta"])
                forecast = {"sql": "pipeline",
                            "demo": _rng.choice(["pipeline", "best_case"]),
                            "proposta": _rng.choice(["best_case", "commit",
                                                     "commit"])}[estagio]
                o = criar_opp(
                    lid, dsql, plano, pais, moeda, segmento, "", estagio,
                    data_demo=ddemo if estagio != "sql" else None,
                    data_proposta=dprop if estagio == "proposta" else None,
                    forecast=forecast,
                    data_prevista=fech + timedelta(days=_rng.randint(20, 60)))
            else:
                o = criar_opp(lid, dsql, plano, pais, moeda, segmento,
                              "ganho", "fechado", ddemo, dprop, fech)
                novos.append(criar_cliente(o))
            gerar_proposta_en(o)
        elif i < n_prop:            # perdido na proposta
            canal = sortear_canal_lead()
            plano = escolher(MIX_PLANOS)
            fech = dia_aleatorio_util(ano, mes)
            dl, tmql, dsql, ddemo, dprop = construir_jornada_ganha(fech, plano)
            lid = criar_lead(dl, canal, pais, moeda, segmento, "sql",
                             ts_mql=tmql, ts_sql=dsql)
            motivo = _rng.choice([m for m in MOTIVOS_PERDA
                                  if m != "Sem resposta"])
            o = criar_opp(lid, dsql, plano, pais, moeda, segmento, "perdido",
                          "fechado", ddemo, dprop, fech, motivo)
            gerar_proposta_en(o)
        elif i < n_demo:            # morreu depois da demo
            canal = sortear_canal_lead()
            dl = dia_aleatorio_util(ano, mes)
            tmql = dl + timedelta(days=_rng.randint(1, 4))
            dsql = dl + timedelta(days=_rng.randint(5, 15))
            ddemo = dsql + timedelta(days=_rng.randint(3, 10))
            fech = ddemo + timedelta(days=_rng.randint(8, 20))
            lid = criar_lead(dl, canal, pais, moeda, _rng.choice(SEGMENTOS),
                             "sql", ts_mql=tmql, ts_sql=dsql)
            motivo = "Sem resposta" if _rng.random() < 0.5 else \
                _rng.choice(MOTIVOS_PERDA)
            criar_opp(lid, dsql, escolher(MIX_PLANOS), pais, moeda,
                      segmento, "perdido", "demo", ddemo, None, fech, motivo)
        elif i < n_sql:             # SQL sem demo
            canal = sortear_canal_lead()
            dl = dia_aleatorio_util(ano, mes)
            tmql = dl + timedelta(days=_rng.randint(1, 4))
            dsql = dl + timedelta(days=_rng.randint(5, 15))
            fech = dsql + timedelta(days=_rng.randint(10, 25))
            lid = criar_lead(dl, canal, pais, moeda, _rng.choice(SEGMENTOS),
                             "sql", ts_mql=tmql, ts_sql=dsql)
            motivo = "Sem resposta" if _rng.random() < 0.6 else \
                _rng.choice(MOTIVOS_PERDA)
            criar_opp(lid, dsql, escolher(MIX_PLANOS), pais, moeda,
                      segmento, "perdido", "sql", None, None, fech, motivo)
        elif i < n_mql:             # só MQL
            dl = dia_aleatorio_util(ano, mes)
            criar_lead(dl, sortear_canal_lead(), pais, moeda,
                       _rng.choice(SEGMENTOS), "mql",
                       ts_mql=dl + timedelta(days=_rng.randint(1, 4)))
        else:                       # só lead
            dl = dia_aleatorio_util(ano, mes)
            criar_lead(dl, sortear_canal_lead(), pais, moeda,
                       _rng.choice(SEGMENTOS), "lead")
    return novos


# ---------------- Propostas EN ----------------
def gerar_proposta_en(opp):
    if opp["pais"] == "Brasil" or not opp["data_proposta"]:
        return
    CT.prop += 1
    preco_usd = PLANOS[opp["plano"]][1]
    anual = round(preco_usd * 12 * 0.8)
    texto = (
        f"COMMERCIAL PROPOSAL — {opp['conta']}\n\n"
        f"1. Executive summary\nSuccess Proposal Business (SPB) will centralize "
        f"{opp['conta']}'s sales pipeline, proposal generation and follow-up "
        f"cadences in a single platform, giving the team full visibility of "
        f"every deal from first touch to close.\n\n"
        f"2. Scope\nPlan: {opp['plano']} — CRM pipeline, automated proposal "
        f"builder, cadence engine, dashboards and e-mail integration.\n\n"
        f"3. Pricing\nMonthly: USD {preco_usd}/month. "
        f"Annual (20% off, billed upfront): USD {anual}/year.\n\n"
        f"4. Implementation timeline\nWeek 1: onboarding and data import. "
        f"Week 2: pipeline setup and team training. Week 3: go-live.\n\n"
        f"5. Next steps\nReply to this proposal to schedule the kickoff call. "
        f"This offer is valid for 15 days."
    )
    n_trocas = _rng.randint(2, min(4, len(OBJECOES) + 1))
    trocas = []
    usadas = _rng.sample(OBJECOES, min(n_trocas - 1, len(OBJECOES)))
    for obj, resp in usadas:
        trocas.append(f"PROSPECT: {obj}\nAE: {resp}")
    if opp["resultado"] == "ganho":
        trocas.append("PROSPECT: That works for us. Please send the contract "
                      "— let's move forward.\nAE: Fantastic! Sending the "
                      "agreement today. Welcome to SPB!")
    elif opp["resultado"] == "perdido":
        trocas.append(f"PROSPECT: We've decided not to move forward for now "
                      f"({opp['motivo_perda'].lower()}). Thanks for your "
                      f"time.\nAE: Understood — I'll leave the door open. "
                      f"Feel free to reach out when timing improves.")
    else:
        trocas.append("PROSPECT: Let me discuss internally and get back to "
                      "you next week.\nAE: Of course — I'll follow up on "
                      "Friday if I don't hear from you.")
    propostas.append({
        "proposta_id": f"P-{CT.prop:04d}", "opp_id": opp["opp_id"],
        "conta": opp["conta"], "plano": opp["plano"],
        "preco_usd_mensal": preco_usd, "preco_usd_anual": anual,
        "texto_proposta_en": texto, "negociacao_en": "\n---\n".join(trocas),
    })


# ---------------- MRR sequencial (calibração mês a mês) ----------------
def mrr_ativo():
    ativos = {c["cliente_id"]: 0.0 for c in clientes}
    for e in eventos:
        if e["tipo"] == "inicio":
            ativos[e["cliente_id"]] = e["mrr_delta_brl"]
        elif e["tipo"] in ("upgrade", "downgrade"):
            ativos[e["cliente_id"]] += e["mrr_delta_brl"]
        elif e["tipo"] == "churn":
            ativos[e["cliente_id"]] = 0.0
    return ativos


def gerar_base_inicial():
    """~45 clientes pré-janela somando ~R$ 28k de MRR (jul/2023–nov/2024),
    com funil completo atrás (mesmas taxas)."""
    alvo, soma, n = 28000.0, 0.0, 0
    meses_pre = [(2023, m) for m in range(7, 13)] + \
                [(2024, m) for m in range(1, 12)]
    while soma < alvo - 900 and n < 60:
        ano, mes = meses_pre[n % len(meses_pre)]
        novos = gerar_cohort(ano, mes, 1)
        for c in novos:
            soma += c["mrr_brl"]
        n += 1


def gerar_janela():
    """jan/2025–jun/2026: curva geométrica 28k → ~95k com churn e expansão."""
    meses = [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 7)]
    alvo_final = 95000.0
    atual = sum(mrr_ativo().values())
    razao = (alvo_final / atual) ** (1 / len(meses))
    alvo = atual
    for (ano, mes) in meses:
        alvo *= razao
        ativos = mrr_ativo()
        mrr_agora = sum(ativos.values())
        # churn ~2,5% do MRR (clientes com 3+ meses de casa)
        alvo_churn = mrr_agora * 0.025
        elegiveis = [c for c in clientes
                     if ativos.get(c["cliente_id"], 0) > 0
                     and (datetime(ano, mes, 1) - c["data_inicio"]).days > 90]
        _rng.shuffle(elegiveis)
        churned = 0.0
        for c in elegiveis:
            valor = ativos[c["cliente_id"]]
            if churned + valor > alvo_churn * 1.15:
                continue
            registrar_evento(c["cliente_id"], dia_aleatorio_util(ano, mes),
                             "churn", "", -valor, _rng.choice(MOTIVOS_CHURN))
            c["status"] = "churned"
            churned += valor
        # expansão: ~1,2% dos clientes ativos fazem upgrade de 1 tier
        expandido = 0.0
        ordem = ["Starter", "Pro", "Business"]
        ativos2 = mrr_ativo()
        candidatos = [c for c in clientes if ativos2.get(c["cliente_id"], 0) > 0
                      and c["plano"] != "Business"]
        n_up = max(1, round(len(candidatos) * 0.012))
        for c in _rng.sample(candidatos, min(n_up, len(candidatos))):
            novo = ordem[ordem.index(c["plano"]) + 1]
            intl = c["pais"] != "Brasil"
            de = (PLANOS[c["plano"]][1] * CAMBIO) if intl else PLANOS[c["plano"]][0]
            para = (PLANOS[novo][1] * CAMBIO) if intl else PLANOS[novo][0]
            registrar_evento(c["cliente_id"], dia_aleatorio_util(ano, mes),
                             "upgrade", novo, para - de, "")
            c["plano"] = novo
            expandido += para - de
        # ganhos novos p/ fechar o alvo do mês
        ticket_medio = 850.0  # BRL aprox. do mix (calibrado no loop abaixo)
        necessario = alvo - (mrr_agora - churned + expandido)
        n_ganhos = max(1, round(necessario / ticket_medio))
        gerar_cohort(ano, mes, n_ganhos)
    # pipeline aberto (mai–jun/2026)
    gerar_cohort(2026, 5, 14, aberto=True)
    gerar_cohort(2026, 6, 18, aberto=True)


# ---------------- Follow-ups ----------------
def gerar_followups():
    for o in opps:
        canais_fu = ["email"] if o["pais"] != "Brasil" else \
            ["email", "whatsapp", "ligacao"]
        gap = {"email": 5, "whatsapp": 2, "ligacao": 3}
        ancora = o["data_demo"] or o["data_criacao"]
        if o["motivo_perda"] == "Sem resposta":
            toques = [("sem_resposta", 1), ("sem_resposta", 2)]
        elif o["resultado"] == "ganho" or o["estagio"] == "proposta":
            toques = [("respondeu", 1)] if _rng.random() < 0.6 else []
        else:
            toques = _rng.choice([[], [("respondeu", 1)],
                                  [("sem_resposta", 1), ("respondeu", 2)]])
        data = ancora
        for resultado, n in toques:
            canal = _rng.choice(canais_fu)
            data = data + timedelta(days=gap[canal])
            CT.fu += 1
            followups.append({"fu_id": f"F-{CT.fu:05d}",
                              "opp_id": o["opp_id"], "canal_toque": canal,
                              "numero_toque": n, "data": data,
                              "resultado": resultado})


# ---------------- Referrals ----------------
def gerar_referrals():
    base = sorted(clientes, key=lambda c: c["data_inicio"])
    for ld in leads:
        if ld["canal"] != "referral":
            continue
        elegiveis = [c for c in base if c["data_inicio"] < ld["data_criacao"]]
        if not elegiveis:
            elegiveis = base[:1]
        ind = _rng.choice(elegiveis)
        CT.ref += 1
        referrals.append({"referral_id": f"R-{CT.ref:03d}",
                          "cliente_indicador_id": ind["cliente_id"],
                          "lead_id": ld["lead_id"],
                          "data": ld["data_criacao"]})


# ---------------- Outreach semanal ----------------
def gerar_outreach():
    outbound = [ld for ld in leads if ld["canal"] == "outbound"]
    por_semana = {}
    for ld in outbound:
        iso = ld["data_criacao"].isocalendar()
        por_semana.setdefault((iso[0], iso[1]), []).append(ld)
    linhas = []
    for i, ((ano, sem), lote) in enumerate(sorted(por_semana.items()), 1):
        seg_foco = _rng.choice(SEGMENTOS)
        conv = len(lote)
        verif = conv + _rng.randint(2, 8)
        linhas.append({"rodada_id": f"W-{i:03d}",
                       "semana_inicio": datetime.fromisocalendar(ano, sem, 1),
                       "segmento_foco": seg_foco,
                       "leads_alvo_encontrados": verif + _rng.randint(3, 12),
                       "leads_verificados": verif,
                       "leads_convertidos_funil": conv})
    return linhas


# ---------------- Dados sujos §12 ----------------
def sujar():
    abertas = [o for o in opps if o["resultado"] == ""]
    _rng.shuffle(abertas)
    n_opp_sujas = max(4, round(len(opps) * 0.02))
    tipos_opp = ["sem_valor_mrr", "sem_data_prevista", "conta_duplicada"]
    for i, o in enumerate(abertas[:n_opp_sujas]):
        tipo = tipos_opp[i % len(tipos_opp)]
        if tipo == "sem_valor_mrr":
            o["mrr_valor"] = None
            o["mrr_brl"] = None
            o["dirty_reason"] = "sem_valor_mrr"
        elif tipo == "sem_data_prevista":
            o["data_prevista_fechamento"] = None
            o["dirty_reason"] = "sem_data_prevista"
        else:
            alvo = _rng.choice([x for x in opps if x["resultado"] == ""
                                and not x["dirty_reason"]
                                and not x["data_proposta"]])
            dup = dict(alvo)
            CT.opp += 1
            dup["opp_id"] = f"O-{CT.opp:04d}"
            dup["conta"] = alvo["conta"].replace(" ", "  ", 1) \
                if " " in alvo["conta"] else alvo["conta"] + " "
            dup["dirty_reason"] = "conta_duplicada"
            opps.append(dup)
    limpos = [ld for ld in leads if not ld["dirty_reason"]]
    _rng.shuffle(limpos)
    n_leads_sujos = max(6, round(len(leads) * 0.03))
    for i, ld in enumerate(limpos[:n_leads_sujos]):
        if i % 2 == 0:
            ld["sdr"] = ""
            ld["dirty_reason"] = "lead_sem_dono"
        else:
            ld["segmento"] = ""
            ld["dirty_reason"] = "segmento_faltando"


# ---------------- Tendências e metas ----------------
def gerar_tendencias():
    linhas = []
    base_seg = {s: _rng.randint(40, 70) for s in SEGMENTOS}
    meses = pd.period_range("2025-01", "2026-06", freq="M")
    for p in meses:
        fator = SAZONAL.get(p.month, 1.0)
        for s in SEGMENTOS:
            dem = min(100, max(5, round(
                base_seg[s] * fator + _rng.randint(-5, 5))))
            linhas.append({"mes": str(p), "segmento": s,
                           "indice_demanda": dem,
                           "ticket_medio_brl": round(
                               _rng.uniform(500, 1800), 2),
                           "indice_aquecimento": min(100, max(
                               5, dem + _rng.randint(-10, 10)))})
    return linhas


def gerar_metas():
    linhas = []
    meses = pd.period_range("2025-01", "2026-06", freq="M")
    for p in meses:
        for s in SDRS:
            linhas.append({"mes": str(p), "vendedor": s, "papel": "SDR",
                           "quota_tipo": "sqls", "quota_valor": 20})
        for a in AES_BR:
            linhas.append({"mes": str(p), "vendedor": a, "papel": "AE",
                           "quota_tipo": "mrr_novo_brl", "quota_valor": 9000})
        linhas.append({"mes": str(p), "vendedor": AE_INTL, "papel": "AE",
                       "quota_tipo": "mrr_novo_brl", "quota_valor": 12000})
        linhas.append({"mes": str(p), "vendedor": "TIME", "papel": "TIME",
                       "quota_tipo": "mrr_novo_brl", "quota_valor": 30000})
    return linhas


# ---------------- Escrita ----------------
def _fmt(df):
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M")
    return df


def gerar(destino=DADOS):
    global leads, opps, clientes, eventos, followups, referrals, propostas
    global _rng, _contas_usadas
    leads, opps, clientes, eventos, followups, referrals, propostas = \
        [], [], [], [], [], [], []
    _contas_usadas = set()
    for c in _ganhos_canal:
        _ganhos_canal[c] = 0
    for attr in ("lead", "opp", "cli", "fu", "ref", "prop", "ev"):
        setattr(CT, attr, 0)
    _rng = random.Random(SEED)

    gerar_base_inicial()
    gerar_janela()
    for ld in leads:  # scores coerentes com o estágio atingido
        ld["score"] = score_por_estagio(ld["estagio_final"])
    gerar_followups()
    gerar_referrals()
    outreach = gerar_outreach()
    sujar()

    destino.mkdir(exist_ok=True)
    tabelas = {
        "leads": pd.DataFrame(leads),
        "oportunidades": pd.DataFrame(opps),
        "clientes": pd.DataFrame(clientes),
        "eventos_clientes": pd.DataFrame(eventos),
        "followups": pd.DataFrame(followups),
        "referrals": pd.DataFrame(referrals),
        "rodadas_outreach": pd.DataFrame(outreach),
        "propostas_en": pd.DataFrame(propostas),
        "tendencias_mercado": pd.DataFrame(gerar_tendencias()),
        "metas": pd.DataFrame(gerar_metas()),
    }
    for nome, df in tabelas.items():
        for col in df.columns:  # datas → string ISO
            if df[col].dtype == "object":
                amostra = df[col].dropna()
                if len(amostra) and isinstance(amostra.iloc[0], datetime):
                    df[col] = df[col].apply(
                        lambda d: d.strftime("%Y-%m-%d %H:%M")
                        if isinstance(d, datetime) else "")
        df.to_csv(destino / f"{nome}.csv", index=False, encoding="utf-8")
    print(f"OK — {len(leads)} leads, {len(opps)} opps, {len(clientes)} "
          f"clientes, {len(eventos)} eventos, MRR final "
          f"R$ {sum(mrr_ativo().values()):,.0f}")


if __name__ == "__main__":
    gerar()
