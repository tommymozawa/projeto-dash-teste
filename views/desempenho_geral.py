import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from core import metrics as m
from core.charts import build_uf_choropleth
from core.components import chart_card, kpi_card, render_chart, render_table, spacer
from core.formatting import brl, pct
from core.theme import CARRIER_COLORS, PALETTE

METAS = {"venda_total": 350_000, "custo_total": 38_000, "otd_pct": 85}


def _chart_evolucao_pedidos_otd(monthly):
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=monthly["mes"], y=monthly["pedidos"], name="Pedidos",
                marker_color=PALETTE["accent_blue"], opacity=0.75, secondary_y=False)
    fig.add_scatter(x=monthly["mes"], y=monthly["otd_pct"], name="OTD %",
                     mode="lines+markers", line=dict(color=PALETTE["accent_orange"], width=3),
                     secondary_y=True)
    fig.add_hline(y=METAS["otd_pct"], line_dash="dot", line_color=PALETTE["critical"],
                   annotation_text="Meta OTD 85%", secondary_y=True)
    fig.update_yaxes(title_text="Pedidos", secondary_y=False)
    fig.update_yaxes(title_text="OTD %", secondary_y=True, range=[0, 100])
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02))
    return fig


def _chart_prazo_previsto_realizado(monthly):
    fig = go.Figure()
    fig.add_bar(x=monthly["mes"], y=monthly["sla_cd_medio"], name="Previsto — CD",
                marker_color=PALETTE["accent_green"])
    fig.add_bar(x=monthly["mes"], y=monthly["prazo_transporte_medio"], name="Previsto — Transporte",
                marker_color=PALETTE["accent_blue"])
    fig.add_scatter(x=monthly["mes"], y=monthly["tempo_total_realizado_medio"], name="Realizado (total)",
                     mode="lines+markers", line=dict(color=PALETTE["accent_orange"], width=3))
    fig.update_layout(barmode="stack", yaxis_title="Dias",
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
    return fig


def _chart_custo_por_uf(uf_df):
    return build_uf_choropleth(uf_df, "custo", "Reds", "Custo (R$)", hover_extra={"pedidos": True})


def _chart_custo_por_transportadora(carrier_df):
    fig = px.pie(carrier_df, names="transportadora", values="custo_total_frete", hole=0.55,
                 color="transportadora", color_discrete_map=CARRIER_COLORS)
    fig.update_traces(textinfo="percent")
    return fig


def _chart_top_produtos(top_df):
    top_df = top_df.sort_values("quantidade")
    fig = px.bar(top_df, x="quantidade", y="sku", orientation="h",
                 color_discrete_sequence=[PALETTE["accent_blue"]],
                 hover_data={"receita": ":.2f"})
    fig.update_layout(yaxis_title="", xaxis_title="Quantidade vendida")
    return fig


def _chart_evolucao_valor_pedido(monthly):
    fig = px.area(monthly, x="mes", y="receita", color_discrete_sequence=[PALETTE["accent_green"]])
    fig.update_traces(line=dict(width=2))
    fig.update_layout(yaxis_title="Valor do Pedido (R$)", xaxis_title="")
    return fig


def _chart_ranking_transportadoras(carrier_df):
    top5 = carrier_df.sort_values("volume", ascending=False).head(5).sort_values("volume")
    fig = px.bar(top5, x="volume", y="transportadora", orientation="h",
                 color="transportadora", color_discrete_map=CARRIER_COLORS)
    fig.update_layout(yaxis_title="", xaxis_title="Nº de pedidos", showlegend=False)
    return fig


def render():
    df = st.session_state["df_filtered"]

    if len(df) == 0:
        st.warning("Nenhum pedido encontrado para os filtros selecionados.")
        return

    venda_total = m.kpi_venda_total(df)
    custo_total = m.kpi_custo_total(df)
    otd_pct = m.kpi_otd_pct(df)
    total_pedidos = m.kpi_total_pedidos(df)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Venda Total", brl(venda_total), venda_total, METAS["venda_total"], True)
    with c2:
        kpi_card("Custo Total", brl(custo_total), custo_total, METAS["custo_total"], False)
    with c3:
        kpi_card("OTD %", pct(otd_pct), otd_pct, METAS["otd_pct"], True, highlight=True)
    with c4:
        kpi_card("Total de Pedidos", f"{total_pedidos:,}".replace(",", "."))

    spacer()

    monthly = m.monthly_summary(df)
    carrier = m.carrier_summary(df)
    uf_df = m.uf_summary(df)
    top_produtos = m.top_produtos(df, 10)

    col_a, col_b = st.columns(2)
    with col_a:
        with chart_card("Evolução mensal de Pedidos e OTD%",
                         "Volume de pedidos por mês frente à meta de pontualidade de 85%."):
            render_chart(_chart_evolucao_pedidos_otd(monthly))
    with col_b:
        with chart_card("Prazo Previsto vs. Realizado",
                         "Dias previstos (CD + Transporte) empilhados contra o total realizado."):
            render_chart(_chart_prazo_previsto_realizado(monthly))

    spacer()

    col_c, col_d = st.columns(2)
    with col_c:
        with chart_card("Custo por UF", "Concentração geográfica do custo de frete."):
            render_chart(_chart_custo_por_uf(uf_df), height=380)
    with col_d:
        with chart_card("Custo por Transportadora", "Participação de cada parceiro no frete total."):
            render_chart(_chart_custo_por_transportadora(carrier))

    spacer()

    col_e, col_f = st.columns(2)
    with col_e:
        with chart_card("Top 10 Produtos/SKUs mais vendidos", "Ranking por quantidade de unidades vendidas."):
            render_chart(_chart_top_produtos(top_produtos))
    with col_f:
        with chart_card("Evolução do Valor do Pedido",
                         "Receita mensal — sem custo de produto na base, não é possível calcular margem real."):
            render_chart(_chart_evolucao_valor_pedido(monthly))

    spacer()

    with chart_card("Ranking de Transportadoras (Top 5 em nº de pedidos)",
                     "Volume de pedidos processados por parceiro logístico."):
        render_chart(_chart_ranking_transportadoras(carrier))

    spacer()

    with chart_card("Resumo Mensal Detalhado", ""):
        table = monthly.copy()
        table["mes"] = table["mes"].dt.strftime("%m/%Y")
        table = table.rename(columns={
            "mes": "Mês", "pedidos": "Pedidos", "receita": "Receita", "custo": "Custo",
            "prazo_total_previsto_medio": "Prazo Total Estimado (dias)",
            "tempo_total_realizado_medio": "Realizado (dias)", "otd_pct": "OTD%",
        })[["Mês", "Pedidos", "Receita", "Custo", "Prazo Total Estimado (dias)", "Realizado (dias)", "OTD%"]]
        styled = table.style.format({
            "Receita": brl, "Custo": brl,
            "Prazo Total Estimado (dias)": "{:.1f}", "Realizado (dias)": "{:.1f}",
            "OTD%": "{:.1f}%",
        }).background_gradient(subset=["OTD%"], cmap="RdYlGn", vmin=50, vmax=100)
        render_table(styled)
