import pandas as pd
import streamlit as st


def _preset_range(df: pd.DataFrame, preset: str):
    max_d = df["data_entrega_realizada"].max()
    min_d = df["data_pedido"].min()
    if preset == "3 meses":
        start = max(max_d - pd.DateOffset(months=3), min_d)
    elif preset == "6 meses":
        start = max(max_d - pd.DateOffset(months=6), min_d)
    else:
        start = min_d
    return start.date(), max_d.date()


def _on_preset_change(df: pd.DataFrame):
    st.session_state["date_range"] = _preset_range(df, st.session_state["preset"])


def init_filter_state(df: pd.DataFrame):
    if "date_range" not in st.session_state:
        st.session_state["date_range"] = _preset_range(df, "Tudo")
    st.session_state.setdefault("preset", "Tudo")
    st.session_state.setdefault("modalidade", "Todas")
    st.session_state.setdefault("canal", "Todos")


def render_global_filters(df: pd.DataFrame):
    init_filter_state(df)
    min_d = df["data_pedido"].min().date()
    max_d = df["data_entrega_realizada"].max().date()

    with st.sidebar:
        st.markdown("#### Filtros")
        st.radio(
            "Período", ["3 meses", "6 meses", "Tudo"], key="preset",
            horizontal=True, on_change=_on_preset_change, args=(df,),
        )
        st.date_input(
            "Ajuste livre", key="date_range", min_value=min_d, max_value=max_d,
        )
        st.selectbox(
            "Modalidade", ["Todas"] + sorted(df["modalidade"].dropna().unique()),
            key="modalidade",
        )
        st.selectbox(
            "Canal de Venda", ["Todos"] + sorted(df["canal_de_venda"].dropna().unique()),
            key="canal",
        )


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    date_range = st.session_state.get("date_range")
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start, end = date_range
    else:
        start, end = df["data_pedido"].min().date(), df["data_entrega_realizada"].max().date()

    mask = df["data_pedido"].dt.date.between(start, end)

    modalidade = st.session_state.get("modalidade", "Todas")
    if modalidade != "Todas":
        mask &= df["modalidade"].eq(modalidade)

    canal = st.session_state.get("canal", "Todos")
    if canal != "Todos":
        mask &= df["canal_de_venda"].eq(canal)

    return df.loc[mask].copy()
