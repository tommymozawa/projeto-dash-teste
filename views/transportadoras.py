import plotly.express as px
import streamlit as st

from core import metrics as m
from core.components import chart_card, render_chart, render_table, spacer
from core.formatting import brl
from core.theme import CARRIER_COLORS


def _chart_participacao_custo(carrier_df):
    fig = px.pie(carrier_df, names="transportadora", values="custo_total_frete", hole=0.55,
                 color="transportadora", color_discrete_map=CARRIER_COLORS)
    fig.update_traces(textinfo="percent")
    return fig


def _chart_participacao_volume(carrier_df):
    fig = px.pie(carrier_df, names="transportadora", values="volume", hole=0.55,
                 color="transportadora", color_discrete_map=CARRIER_COLORS)
    fig.update_traces(textinfo="percent")
    return fig


def _chart_sla_vs_custo(carrier_df):
    fig = px.scatter(
        carrier_df, x="custo_por_kg", y="sla_global_pct", size="volume",
        color="transportadora", color_discrete_map=CARRIER_COLORS, text="transportadora",
        size_max=45, hover_data={"custo_por_kg": ":.2f", "sla_global_pct": ":.1f", "volume": True},
    )
    fig.add_hline(y=85, line_dash="dot", annotation_text="Meta OTD 85%")
    fig.update_traces(textposition="top center")
    fig.update_layout(xaxis_title="Custo por Kg (R$)", yaxis_title="SLA Global (%)", showlegend=False)
    return fig


def render():
    df = st.session_state["df_filtered"]

    if len(df) == 0:
        st.warning("Nenhum pedido encontrado para os filtros selecionados.")
        return

    carrier = m.carrier_summary(df)

    with chart_card("Performance de Parceiros",
                     "Comparativo de volume, SLA e custo entre transportadoras — cores destacam SLA e Custo/Kg."):
        table = carrier[["transportadora", "volume", "sla_global_pct", "prazo_realizado_medio",
                          "custo_total_frete", "custo_por_kg"]].rename(columns={
            "transportadora": "Transportadora", "volume": "Volume de Pedidos",
            "sla_global_pct": "SLA Global (%)", "prazo_realizado_medio": "Prazo Realizado Médio (dias)",
            "custo_total_frete": "Custo Total de Frete", "custo_por_kg": "Custo por Kg",
        })
        styled = table.style.format({
            "SLA Global (%)": "{:.1f}%", "Prazo Realizado Médio (dias)": "{:.1f}",
            "Custo Total de Frete": brl, "Custo por Kg": brl,
        }).background_gradient(
            subset=["SLA Global (%)"], cmap="RdYlGn", vmin=50, vmax=100,
        ).background_gradient(
            subset=["Custo por Kg"], cmap="RdYlGn_r",
            vmin=carrier["custo_por_kg"].min(), vmax=carrier["custo_por_kg"].max(),
        )
        render_table(styled)

    spacer()

    col_a, col_b = st.columns(2)
    with col_a:
        with chart_card("Participação por Custo", "Fatia de cada transportadora no frete total."):
            render_chart(_chart_participacao_custo(carrier))
    with col_b:
        with chart_card("Participação por Volume", "Fatia de cada transportadora no total de pedidos."):
            render_chart(_chart_participacao_volume(carrier))

    spacer()

    st.markdown("#### Oportunidades de Melhoria")
    with chart_card("SLA% vs. Custo por Kg",
                     "Parceiros no canto superior esquerdo entregam mais rápido gastando menos por kg."):
        render_chart(_chart_sla_vs_custo(carrier), height=400)
