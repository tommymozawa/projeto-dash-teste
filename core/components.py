from contextlib import contextmanager

import pandas as pd
import streamlit as st

from core.formatting import delta_vs_meta
from core.theme import PALETTE


def kpi_card(label: str, value_str: str, valor: float = None, meta: float = None,
             higher_is_better: bool = True, highlight: bool = False):
    delta_html = '<div class="kpi-delta"></div>'
    if valor is not None and meta is not None:
        diff_pct, arrow, status = delta_vs_meta(valor, meta, higher_is_better)
        delta_html = (
            f'<div class="kpi-delta {status}">{arrow} {diff_pct:+.1f}% vs meta</div>'
        )
    highlight_class = " highlight" if highlight else ""
    st.markdown(
        f"""
        <div class="kpi-card{highlight_class}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value_str}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


@contextmanager
def chart_card(title: str, insight: str = ""):
    with st.container(border=True):
        st.markdown('<div class="chart-card-marker"></div>', unsafe_allow_html=True)
        st.markdown(f"<h3>{title}</h3>", unsafe_allow_html=True)
        if insight:
            st.markdown(f'<p class="chart-insight">{insight}</p>', unsafe_allow_html=True)
        yield


def render_chart(fig, height: int = 360):
    """Render a Plotly figure using our custom template, bypassing Streamlit's
    own default theme wrapper (which would otherwise override our colors).

    paper_bgcolor/plot_bgcolor are forced explicitly on the figure itself (not
    just via the registered template) because Streamlit's frontend has been
    observed to drop/ignore template-level backgrounds even with theme=None.
    automargin on both axes + a generous default margin keep long axis labels
    (e.g. SKU codes, carrier names) from being clipped at the card edge.
    """
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=PALETTE["card_text"],
        legend_font_color=PALETTE["card_text"],
        title_font_color=PALETTE["card_text"],
        height=height,
        margin=dict(l=60, r=30, t=30, b=50),
    )
    fig.update_xaxes(tickfont_color=PALETTE["card_text"], title_font_color=PALETTE["card_text"],
                      automargin=True)
    fig.update_yaxes(tickfont_color=PALETTE["card_text"], title_font_color=PALETTE["card_text"],
                      automargin=True)
    st.plotly_chart(fig, width="stretch", theme=None)


def spacer(height: str = "1.4rem"):
    st.markdown(f'<div class="section-spacer" style="height:{height}"></div>',
                unsafe_allow_html=True)


def render_table(styler, index: bool = False):
    """Render a pandas Styler (or DataFrame) as a real HTML table matching the
    chart-card cream background — st.dataframe renders via a canvas widget
    that always follows Streamlit's global (dark) theme and can't be recolored
    with CSS, so it never matches the card it sits in."""
    if isinstance(styler, pd.DataFrame):
        styler = styler.style
    styler = styler.hide(axis="index") if not index else styler
    html = styler.set_table_attributes('class="tommy-table"').to_html()
    st.markdown(f'<div class="tommy-table-wrap">{html}</div>', unsafe_allow_html=True)


def render_table_with_bars(df: pd.DataFrame, bar_cols: dict, formats: dict = None):
    """Render a DataFrame as HTML with inline mini progress-bars for the given
    columns (visual equivalent of st.column_config.ProgressColumn, but as real
    HTML so it can be themed to match the card background).

    bar_cols: {column_name: max_value}
    formats: {column_name: format_string} applied to the numeric label shown on the bar
    """
    formats = formats or {}
    cols = list(df.columns)
    head = "".join(f"<th>{c}</th>" for c in cols)
    rows_html = []
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            val = row[c]
            if c in bar_cols:
                max_v = bar_cols[c] or 1
                pct = max(0.0, min(100.0, (val / max_v) * 100)) if max_v else 0
                label = formats.get(c, "{}").format(val)
                cells.append(
                    f'<td><div class="mini-bar-track">'
                    f'<div class="mini-bar-fill" style="width:{pct:.1f}%"></div>'
                    f'<div class="mini-bar-label">{label}</div></div></td>'
                )
            else:
                label = formats.get(c, "{}").format(val) if c in formats else val
                cells.append(f'<td class="num">{label}</td>')
        rows_html.append(f"<tr>{''.join(cells)}</tr>")
    html = (
        '<div class="tommy-table-wrap"><table class="tommy-table">'
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(rows_html)}</tbody></table></div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def app_header(subtitle: str):
    st.markdown(
        f"""
        <div class="app-header">
            <div class="app-header-icon">🚚</div>
            <div>
                <h1>Desempenho Operacional</h1>
                <p>{subtitle}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def app_footer(generated_on: str):
    st.markdown(
        f'<div class="app-footer">Dados fictícios — gerado em {generated_on}</div>',
        unsafe_allow_html=True,
    )
