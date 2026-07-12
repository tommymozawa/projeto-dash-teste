from datetime import date

import streamlit as st

from core.components import app_header, app_footer
from core.data_loader import load_pedidos
from core.filters import render_global_filters, apply_filters
from core.theme import apply_theme
from views import desempenho_geral, transportadoras, por_regiao

st.set_page_config(page_title="Desempenho Operacional — TommyStore", layout="wide")
apply_theme()

df_raw = load_pedidos()
render_global_filters(df_raw)
df_filtered = apply_filters(df_raw)
st.session_state["df_filtered"] = df_filtered

start, end = st.session_state["date_range"]
app_header(f"{start.strftime('%d/%m/%Y')} — {end.strftime('%d/%m/%Y')}")

pg = st.navigation([
    st.Page(desempenho_geral.render, title="Desempenho Geral", icon=":material/bar_chart:",
            url_path="desempenho-geral"),
    st.Page(transportadoras.render, title="Transportadoras", icon=":material/local_shipping:",
            url_path="transportadoras"),
    st.Page(por_regiao.render, title="Por Região", icon=":material/public:",
            url_path="por-regiao"),
])
pg.run()

app_footer(date.today().strftime("%d/%m/%Y"))
