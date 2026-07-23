# -*- coding: utf-8 -*-
"""SPB — design system e helpers compartilhados (usar em TODAS as páginas).
Identidade: assinatura/papelaria fina. Creme #F5EFE6 · marrom espresso
#4A3428 · caramelo #B08968. Paleta de gráficos validada (dataviz, 19/07)."""
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from i18n import t

BASE = Path(__file__).parent
ASSETS = BASE / "assets"


def _marca_data_uri():
    """Lê a marca d'água, reduz e devolve como data URI (leve, embutido)."""
    import base64
    import io
    arq = ASSETS / "marcadagua.png"
    if not arq.exists():
        return ""
    try:
        from PIL import Image
        img = Image.open(arq).convert("RGBA")
        img.thumbnail((360, 360))
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        dados = buf.getvalue()
    except Exception:
        dados = arq.read_bytes()
    return "data:image/png;base64," + base64.b64encode(dados).decode()


MARCA_URI = _marca_data_uri()

# ---------- Cores (NÃO alterar sem revalidar no script da skill dataviz) ----------
CREME = "#F5EFE6"
CREME_2 = "#EFE6D8"        # cards / sidebar
ESPRESSO = "#4A3428"       # texto e títulos
CARAMELO = "#B08968"       # acentos, links, deltas neutros
MARROM_SUAVE = "#7A6455"   # texto secundário
# Séries de gráfico (ordem FIXA — nunca ciclar nem reordenar por rank).
# Revalidada 23/07 (mais rica/profunda, menos "crayon-box"; script dataviz OK):
SERIES = ["#A85D1B", "#00897A", "#5457B0", "#A8306E", "#64741A"]

# Rampa da MARCA (espresso→caramelo claro) para barras rankeadas de 1 série —
# a identidade está no rótulo do eixo, então cor única/gradiente na paleta do
# site fica mais executivo que 5 matizes. Escuro = maior.
RAMPA_MARROM = ["#4A3428", "#6B4E37", "#8B6A4A", "#B08968", "#C9A886"]


def tons_marrom(n):
    """n tons da rampa da marca, do mais escuro (rank 1) ao mais claro."""
    if n <= 1:
        return [CARAMELO]
    idx = [round(i * (len(RAMPA_MARROM) - 1) / (n - 1)) for i in range(n)]
    return [RAMPA_MARROM[i] for i in idx]
BOM = "#3B6D11"            # status positivo
RUIM = "#A32D2D"           # status negativo
GRADE = "#E3D8C6"          # gridlines sutis

FONTE = "'Inter', -apple-system, sans-serif"
FONTE_TITULO = "'Fraunces', Georgia, serif"       # títulos de gráfico (legível)
FONTE_ASSINATURA = "'Dancing Script', cursive"    # título da página (marca)


# ---------- Login (chamar no topo de TODA página) ----------
def exigir_login():
    """Login gate. Se SENHA_APP não estiver nos secrets (ou estiver vazio),
    o app fica aberto — ideal pra portfólio. Pra habilitar: adicionar
    SENHA_APP = "suasenha" em .streamlit/secrets.toml (local) ou nos
    Secrets do Streamlit Cloud (deploy)."""
    senha_app = st.secrets.get("SENHA_APP", "")
    if not senha_app or st.session_state.get("autenticado"):
        return
    st.markdown(
        f"<div style='text-align:center;padding:2rem 0 1rem'>"
        f"<h2 style='color:{ESPRESSO};font-weight:500'>Success Proposal "
        f"Business</h2><p style='color:{MARROM_SUAVE}'>Acesso restrito · "
        f"Restricted access</p></div>", unsafe_allow_html=True)
    senha = st.text_input("Senha / Password", type="password")
    if senha and senha == senha_app:
        st.session_state["autenticado"] = True
        st.rerun()
    elif senha:
        st.error("Senha incorreta / Wrong password")
    st.stop()


# ---------- Setup visual da página (chamar logo após exigir_login) ----------
def preparar_pagina(chave_titulo):
    """Idioma no sidebar, logo, CSS global e título padronizado."""
    with st.sidebar:
        if (ASSETS / "logo.png").exists():
            st.image(str(ASSETS / "logo.png"), use_container_width=True)
        st.radio("Idioma / Language", ["pt", "en"], key="idioma",
                 horizontal=True,
                 format_func=lambda x: "Português" if x == "pt" else "English")
    st.markdown(_CSS, unsafe_allow_html=True)
    # marca d'água translúcida fixa (imagem da Gabriela) em toda página
    if MARCA_URI:
        st.markdown(f"<img class='spb-marca' src='{MARCA_URI}' alt=''>",
                    unsafe_allow_html=True)
    st.markdown(f"<h1 class='spb-titulo'>{t(chave_titulo)}</h1>",
                unsafe_allow_html=True)
    sub = t(chave_titulo + "_sub")
    if sub:
        st.markdown(f"<p class='spb-sub'>{sub}</p>", unsafe_allow_html=True)
    box_oquee(chave_titulo)


_CSS = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Dancing+Script:wght@600;700&family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] {{ font-family: {FONTE}; }}
.stApp {{ background-color: {CREME}; }}
div[data-testid="stAppViewBlockContainer"] {{ max-width: 1180px; margin: 0 auto; }}
img.spb-marca {{ position: fixed; bottom: 16px; right: 20px; z-index: 999;
  width: 130px; height: auto; opacity: .18; pointer-events: none;
  user-select: none; }}
h1.spb-titulo {{ font-family: {FONTE_ASSINATURA}; color: {ESPRESSO};
  font-weight: 700; font-size: 3rem; line-height: 1.1; text-align: center;
  margin: .3rem 0 0; }}
p.spb-sub {{ color: {MARROM_SUAVE}; font-size: 1rem; margin: .1rem 0 0;
  text-align: center; }}
div[data-testid="stExpander"] {{ max-width: 660px; margin: .6rem auto 0; }}
section[data-testid="stSidebar"] {{ background-color: {CREME_2}; }}
div[data-testid="stExpander"] {{ border: 1px solid {GRADE};
  border-radius: 10px; background: #FBF7F0; }}
a {{ color: {CARAMELO} !important; }}
.spb-kpis {{ display: flex; gap: 14px; flex-wrap: wrap; margin: 1rem 0; }}
.spb-card {{ flex: 1; min-width: 150px; background: #FFFDF9;
  border: 1px solid {GRADE}; border-radius: 12px; padding: 14px 18px; }}
.spb-card .rotulo {{ color: {MARROM_SUAVE}; font-size: .8rem;
  text-transform: uppercase; letter-spacing: .06em;
  border-bottom: 1px dotted {MARROM_SUAVE}; cursor: help;
  position: relative; display: inline-block; }}
.spb-card .rotulo[data-tip]:hover::after {{
  content: attr(data-tip); position: absolute; bottom: 135%; left: 0;
  background: {ESPRESSO}; color: {CREME}; padding: 8px 12px;
  border-radius: 8px; font-size: .78rem; font-weight: 400;
  text-transform: none; letter-spacing: normal; white-space: normal;
  width: 230px; z-index: 20; box-shadow: 0 4px 12px rgba(74,52,40,.25); }}
.spb-card .rotulo[data-tip]:hover::before {{
  content: ""; position: absolute; bottom: 118%; left: 10px;
  border: 6px solid transparent; border-top-color: {ESPRESSO}; z-index: 20; }}
.spb-card .valor {{ color: {ESPRESSO}; font-size: 1.7rem; font-weight: 600;
  line-height: 1.2; }}
.spb-card .delta {{ font-size: .85rem; }}
hr.spb-div {{ border: none; border-top: 1px solid {GRADE};
  margin: 1.6rem 0; }}
h3.spb-chart-titulo {{ font-family: {FONTE_TITULO}; color: {ESPRESSO};
  font-size: 1.15rem; font-weight: 600; margin: 0 0 .1rem 0;
  text-align: center; }}
.spb-card .valor {{ font-family: {FONTE}; }}
p.spb-chart-sub {{ color: {MARROM_SUAVE}; font-size: .82rem;
  margin: 0 0 .6rem 0; text-align: center; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: #FFFDF9;
  border: 1px solid {GRADE} !important; border-radius: 12px;
  box-shadow: 0 1px 3px rgba(74,52,40,.06); padding: 4px 6px; }}
</style>"""


# ---------- Componentes ----------
def kpi_cards(itens):
    """itens: lista de (rotulo, valor, delta_texto|None, positivo|None,
    conceito|None). O 5º campo (conceito) vira tooltip nativo — passa o
    mouse no rótulo e aparece a definição.
    Ex.: [("MRR", "R$ 94.666", "+7,1% vs mês ant.", True,
           "Soma das mensalidades ativas."), ...]"""
    html = "<div class='spb-kpis'>"
    for item in itens:
        rotulo, valor, delta, positivo = item[:4]
        conceito = item[4] if len(item) > 4 else None
        cor = BOM if positivo else RUIM if positivo is False else MARROM_SUAVE
        d = f"<div class='delta' style='color:{cor}'>{delta}</div>" if delta else ""
        tip = f" data-tip='{conceito}'" if conceito else ""
        html += (f"<div class='spb-card'><div class='rotulo'{tip}>{rotulo}</div>"
                 f"<div class='valor'>{valor}</div>{d}</div>")
    st.markdown(html + "</div>", unsafe_allow_html=True)


def insight(texto):
    """Caixa de insight automático — aparece sozinha abaixo do gráfico com a
    leitura pronta do dado (borda caramelo à esquerda, fundo suave)."""
    st.markdown(
        f"<div style='background:#FBF3E9;border-left:3px solid {CARAMELO};"
        f"border-radius:0 8px 8px 0;padding:9px 14px;margin:.2rem 0 1rem;"
        f"color:{ESPRESSO};font-size:.86rem;line-height:1.4'>"
        f"<span style='color:{CARAMELO};font-weight:600'>Leitura&nbsp;·&nbsp;</span>"
        f"{texto}</div>", unsafe_allow_html=True)


def legenda(pares):
    """Legenda curta de siglas/termos abaixo de um gráfico.
    pares: lista de (termo, explicação curta). Ex.: [("MQL", "lead
    qualificado por perfil"), ("SQL", "qualificado por vendas")]."""
    itens = " &nbsp;·&nbsp; ".join(
        f"<b style='color:{ESPRESSO}'>{termo}</b> {exp}" for termo, exp in pares)
    st.markdown(
        f"<p style='color:{MARROM_SUAVE};font-size:.8rem;margin:-.4rem 0 1rem;"
        f"text-align:center'>{itens}</p>", unsafe_allow_html=True)


def box_oquee(chave):
    texto = t(chave + "_oquee")
    if texto:
        with st.expander(t("oquee_titulo")):
            st.markdown(texto)


def divisor():
    if (ASSETS / "divisor.png").exists():
        c = st.columns([1, 2, 1])[1]
        c.image(str(ASSETS / "divisor.png"), use_container_width=True)
    else:
        st.markdown("<hr class='spb-div'>", unsafe_allow_html=True)


# ---------- Formatação BR (só na exibição, nunca nos dados) ----------
def fmt_brl(x, centavos=False):
    if x is None or pd.isna(x):
        return "—"
    s = f"{x:,.2f}" if centavos else f"{x:,.0f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(x, casas=1):
    if x is None or pd.isna(x):
        return "—"
    return f"{x * 100:.{casas}f}".replace(".", ",") + "%"


def fmt_int(x):
    return "—" if x is None or pd.isna(x) else f"{x:,.0f}".replace(",", ".")


# ---------- Template plotly único ----------
_tpl = go.layout.Template()
_tpl.layout = go.Layout(
    font=dict(family=FONTE, color=ESPRESSO, size=13),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFDF9",
    colorway=SERIES, margin=dict(l=10, r=20, t=36, b=10),
    xaxis=dict(gridcolor=GRADE, linecolor=GRADE, zeroline=False,
               tickfont=dict(color=MARROM_SUAVE, size=12)),
    yaxis=dict(gridcolor=GRADE, linecolor=GRADE, zeroline=False,
               tickfont=dict(color=MARROM_SUAVE, size=12)),
    legend=dict(orientation="h", yanchor="bottom", y=1.05, x=0,
               font=dict(size=12, color=MARROM_SUAVE)),
    hoverlabel=dict(bgcolor="#FFFDF9", bordercolor=GRADE,
                    font=dict(color=ESPRESSO, size=13)),
)
pio.templates["spb"] = _tpl
pio.templates.default = "spb"

PLOTLY_CONFIG = {"displayModeBar": False}


def grafico(fig, titulo=None, sub=None, altura=340):
    """Renderiza o plotly DENTRO de um card (borda/sombra igual aos KPIs),
    com título em HTML (nunca no próprio plotly — mantém tipografia única)."""
    fig.update_layout(height=altura, title="")
    with st.container(border=True):
        if titulo:
            st.markdown(f"<h3 class='spb-chart-titulo'>{titulo}</h3>",
                       unsafe_allow_html=True)
        if sub:
            st.markdown(f"<p class='spb-chart-sub'>{sub}</p>",
                       unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)


# ---------- Banco ----------
@st.cache_resource
def conexao():
    return sqlite3.connect(BASE / "spb.db", check_same_thread=False)


@st.cache_data
def consultar(sql, params=None):
    return pd.read_sql(sql, conexao(), params=params)
