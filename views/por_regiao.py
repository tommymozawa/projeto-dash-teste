import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core import metrics as m
from core.charts import build_uf_choropleth
from core.components import chart_card, render_chart, render_table_with_bars, spacer
from core.regions import REGIAO_ORDER
from core.theme import PALETTE, REGION_COLORS


def _chart_receita_por_uf(uf_df):
    return build_uf_choropleth(uf_df, "receita", "Greens", "Receita (R$)", hover_extra={"pedidos": True})


def _chart_custo_por_uf(uf_df):
    return build_uf_choropleth(uf_df, "custo", "Reds", "Custo (R$)", hover_extra={"pedidos": True})


def _chart_lead_time_regiao(region_df):
    region_df = region_df.set_index("regiao").reindex(
        [r for r in REGIAO_ORDER if r in region_df["regiao"].values]
    ).reset_index()
    fig = go.Figure()
    fig.add_bar(y=region_df["regiao"], x=region_df["tempo_cd_medio"], name="CD",
                orientation="h", marker_color=PALETTE["accent_blue"])
    fig.add_bar(y=region_df["regiao"], x=region_df["tempo_transporte_medio"], name="Transporte",
                orientation="h", marker_color=PALETTE["accent_orange"])
    fig.update_layout(barmode="stack", xaxis_title="Dias (média)", yaxis_title="",
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
    return fig


def _chart_participacao_custo(region_df):
    fig = px.pie(region_df, names="regiao", values="custo", hole=0.55,
                 color="regiao", color_discrete_map=REGION_COLORS)
    fig.update_traces(textinfo="percent")
    return fig


def _chart_participacao_volume(region_df):
    fig = px.pie(region_df, names="regiao", values="pedidos", hole=0.55,
                 color="regiao", color_discrete_map=REGION_COLORS)
    fig.update_traces(textinfo="percent")
    return fig


def render():
    df = st.session_state["df_filtered"]

    if len(df) == 0:
        st.warning("Nenhum pedido encontrado para os filtros selecionados.")
        return

    uf_df = m.uf_summary(df)
    region_df = m.region_summary(df)

    col_a, col_b = st.columns(2)
    with col_a:
        with chart_card("Mapa de Calor — Receita por UF", "Concentração geográfica das vendas."):
            render_chart(_chart_receita_por_uf(uf_df), height=380)
    with col_b:
        with chart_card("Mapa de Calor — Custo por UF", "Concentração geográfica do custo de frete."):
            render_chart(_chart_custo_por_uf(uf_df), height=380)

    spacer()

    with chart_card("Visão Regional Detalhada",
                     "Pedidos, OTD%, prazo médio e custo de frete por região."):
        table = region_df.rename(columns={
            "regiao": "Região", "pedidos": "Pedidos", "otd_pct": "OTD%",
            "prazo_medio": "Prazo Médio (dias)", "custo": "Custo de Frete",
        })[["Região", "Pedidos", "OTD%", "Prazo Médio (dias)", "Custo de Frete"]]
        render_table_with_bars(
            table,
            bar_cols={
                "Pedidos": float(table["Pedidos"].max()),
                "OTD%": 100.0,
                "Custo de Frete": float(table["Custo de Frete"].max()),
            },
            formats={
                "Pedidos": "{:.0f}", "OTD%": "{:.1f}%", "Custo de Frete": "R$ {:,.0f}",
                "Prazo Médio (dias)": "{:.1f}",
            },
        )

    spacer()

    with chart_card("Lead Time por Região", "Tempo médio de CD e Transporte, empilhado por região."):
        render_chart(_chart_lead_time_regiao(region_df))

    spacer()

    col_c, col_d = st.columns(2)
    with col_c:
        with chart_card("Participação por Custo", "Fatia de cada região no custo de frete total."):
            render_chart(_chart_participacao_custo(region_df))
    with col_d:
        with chart_card("Participação por Volume", "Fatia de cada região no total de pedidos."):
            render_chart(_chart_participacao_volume(region_df))
