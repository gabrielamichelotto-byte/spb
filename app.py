# -*- coding: utf-8 -*-
"""SPB RevOps — ponto de entrada. Login + navegação com títulos próprios."""
import streamlit as st

st.set_page_config(
    page_title="SPB RevOps",
    page_icon="assets/icone.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

from paginas_lib import exigir_login
from i18n import t

exigir_login()

# idioma precisa existir antes de montar os títulos do menu
st.session_state.setdefault("idioma", "pt")

paginas = [
    st.Page("pages/1_Visao_Executiva.py", title=t("visao"),
            icon=":material/trending_up:", default=True),
    st.Page("pages/2_Funil_Pipeline.py", title=t("funil"),
            icon=":material/filter_alt:"),
    st.Page("pages/3_Negocios_WinLoss.py", title=t("negocios"),
            icon=":material/handshake:"),
    st.Page("pages/4_Plano_Acao.py", title=t("plano_acao"),
            icon=":material/checklist:"),
]

st.navigation(paginas).run()
