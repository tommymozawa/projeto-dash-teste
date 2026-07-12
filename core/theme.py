import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Earthy, editorial-toned accents chosen to harmonize with the wine/cream page
# theme instead of clashing bright primaries.
TEAL = "#3E7C7B"
TERRACOTTA = "#C97C4F"
GOLD = "#B99A4B"
PLUM = "#7D5A82"
OLIVE = "#6E7F45"
RUST = "#A65141"

PALETTE = {
    "bg": "#94121f",
    "bg_secondary": "#6f0e17",
    "card": "#f8facf",
    "card_text": "#3d0a10",
    "text": "#f5e9d8",
    "text_muted": "#e3c9c0",
    "accent_green": OLIVE,
    "accent_blue": TEAL,
    "accent_orange": TERRACOTTA,
    "good": "#4C8C6B",
    "warn": GOLD,
    "critical": "#B23A32",
    "grid": "rgba(245, 233, 216, 0.12)",
}

CARRIER_COLORS = {
    "Braspress": OLIVE,
    "Jadlog": RUST,
    "Jamef": TEAL,
    "Loggi": TERRACOTTA,
    "Sedex": PLUM,
    "TNT": GOLD,
}

REGION_COLORS = {
    "Norte": OLIVE,
    "Nordeste": TERRACOTTA,
    "Centro-Oeste": GOLD,
    "Sudeste": TEAL,
    "Sul": PLUM,
}

PLOTLY_TEMPLATE_NAME = "tommy_dark"


def _register_plotly_template():
    template = go.layout.Template()
    template.layout = go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=PALETTE["card_text"], size=13),
        colorway=[TEAL, TERRACOTTA, GOLD, PLUM, OLIVE, RUST],
        xaxis=dict(gridcolor="rgba(61,10,16,0.08)", zerolinecolor="rgba(61,10,16,0.15)",
                    automargin=True),
        yaxis=dict(gridcolor="rgba(61,10,16,0.08)", zerolinecolor="rgba(61,10,16,0.15)",
                    automargin=True),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=60, r=30, t=40, b=50),
    )
    pio.templates[PLOTLY_TEMPLATE_NAME] = template
    pio.templates.default = PLOTLY_TEMPLATE_NAME


def apply_theme():
    _register_plotly_template()
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }}

        .stApp {{
            background: linear-gradient(180deg, {PALETTE["bg"]} 0%, {PALETTE["bg_secondary"]} 100%);
        }}

        section[data-testid="stSidebar"] {{
            background-color: {PALETTE["bg_secondary"]};
        }}

        div[data-testid="stHorizontalBlock"] {{
            align-items: stretch;
        }}
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
            display: flex;
            flex-direction: column;
        }}
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div {{
            flex: 1;
            display: flex;
            flex-direction: column;
        }}
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stMarkdownContainer"] {{
            height: 100%;
        }}

        .section-spacer {{
            height: 1.4rem;
        }}

        .app-header {{
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
            border-radius: 16px;
            background: rgba(0,0,0,0.18);
            border: 1px solid rgba(245,233,216,0.10);
            display: flex;
            align-items: center;
            gap: 0.9rem;
        }}
        .app-header .app-header-icon {{
            font-size: 2.1rem;
            line-height: 1;
        }}
        .app-header h1 {{
            color: {PALETTE["text"]};
            font-weight: 800;
            font-size: 1.8rem;
            margin: 0;
        }}
        .app-header p {{
            color: {PALETTE["text_muted"]};
            margin: 0.25rem 0 0 0;
            font-size: 0.95rem;
        }}

        .kpi-card {{
            background: {PALETTE["card"]};
            color: {PALETTE["card_text"]};
            border-radius: 16px;
            padding: 1.1rem 1.3rem;
            box-shadow: 0 4px 18px rgba(0,0,0,0.25);
            border: 1px solid rgba(61,10,16,0.06);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            animation: fadeIn 0.5s ease both;
            height: 100%;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .kpi-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 10px 26px rgba(0,0,0,0.32);
        }}
        .kpi-card.highlight {{
            background: linear-gradient(135deg, {PALETTE["card"]} 0%, #fff6e0 100%);
            box-shadow: 0 0 0 2px {PALETTE["accent_orange"]}, 0 10px 30px rgba(0,0,0,0.35);
        }}
        .kpi-label {{
            font-size: 0.82rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            opacity: 0.72;
            margin-bottom: 0.35rem;
        }}
        .kpi-value {{
            font-size: 1.5rem;
            font-weight: 800;
            line-height: 1.15;
            white-space: nowrap;
        }}
        .kpi-delta {{
            margin-top: 0.4rem;
            font-size: 0.85rem;
            font-weight: 700;
            min-height: 1.2em;
        }}
        .kpi-delta.good {{ color: #1f7a52; }}
        .kpi-delta.critical {{ color: #a4272f; }}

        div[data-testid="stLayoutWrapper"]:has(> div[data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"] > div[data-testid="stMarkdown"] div.chart-card-marker) {{
            background: linear-gradient(135deg, #faf8e8 0%, #f1ead2 100%);
            border: 1px solid rgba(61,10,16,0.08);
            border-radius: 16px;
            padding: 0.5rem 0.6rem 0.6rem 0.6rem;
            margin-bottom: 0;
            box-shadow: 0 4px 18px rgba(0,0,0,0.20);
            animation: fadeIn 0.6s ease both;
            color: {PALETTE["card_text"]};
            overflow: hidden;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        div[data-testid="stLayoutWrapper"]:has(> div[data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"] > div[data-testid="stMarkdown"] div.chart-card-marker):hover {{
            transform: translateY(-4px);
            box-shadow: 0 10px 26px rgba(0,0,0,0.32);
        }}
        .chart-card h3 {{
            color: {PALETTE["card_text"]};
            font-size: 1.05rem;
            font-weight: 700;
            margin: 0 0 0.15rem 0;
        }}
        .chart-insight {{
            color: {PALETTE["card_text"]};
            opacity: 0.65;
            font-size: 0.85rem;
            margin: 0.3rem 0 0.5rem 0;
        }}

        .tommy-table-wrap {{
            overflow-x: auto;
        }}
        table.tommy-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.88rem;
            color: {PALETTE["card_text"]};
        }}
        table.tommy-table thead th {{
            text-align: left;
            font-weight: 700;
            text-transform: uppercase;
            font-size: 0.72rem;
            letter-spacing: 0.03em;
            opacity: 0.7;
            padding: 0.5rem 0.7rem;
            border-bottom: 2px solid rgba(61,10,16,0.15);
        }}
        table.tommy-table tbody td {{
            padding: 0.5rem 0.7rem;
            border-bottom: 1px solid rgba(61,10,16,0.08);
        }}
        table.tommy-table tbody tr:hover td {{
            background: rgba(61,10,16,0.05);
        }}
        table.tommy-table .num {{
            text-align: right;
            font-variant-numeric: tabular-nums;
        }}
        .mini-bar-track {{
            position: relative;
            background: rgba(61,10,16,0.10);
            border-radius: 6px;
            height: 1.1rem;
            min-width: 90px;
            overflow: hidden;
        }}
        .mini-bar-fill {{
            position: absolute;
            top: 0; left: 0; bottom: 0;
            border-radius: 6px;
            background: {TEAL};
        }}
        .mini-bar-label {{
            position: relative;
            z-index: 1;
            font-size: 0.78rem;
            padding: 0 0.4rem;
            line-height: 1.1rem;
            white-space: nowrap;
        }}

        .app-footer {{
            text-align: center;
            color: {PALETTE["text_muted"]};
            font-size: 0.8rem;
            opacity: 0.65;
            padding: 1.5rem 0 0.5rem 0;
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
