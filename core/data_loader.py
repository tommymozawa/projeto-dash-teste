import pandas as pd
import streamlit as st

from core.regions import UF_TO_REGIAO

PEDIDOS_COLUMN_MAP = {
    "ID Pedido": "id_pedido",
    "Data Pedido": "data_pedido",
    "Data Separação": "data_separacao",
    "Data Faturamento": "data_faturamento",
    "Data Expedição": "data_expedicao",
    "Data Entrega Prevista": "data_entrega_prevista",
    "Data Entrega Realizada": "data_entrega_realizada",
    "Status": "status",
    "Atraso": "atraso",
    "UF": "uf",
    "Cidade": "cidade",
    "Transportadora": "transportadora",
    "Modalidade": "modalidade",
    "Valor Pedido": "valor_pedido",
    "Custo Frete": "custo_frete",
    "SKU": "sku",
    "Quantidade": "quantidade",
    "Peso": "peso",
    "Cliente": "cliente",
    "Canal de Venda": "canal_de_venda",
    "Método Pagamento": "metodo_pagamento",
    "SLA CD (Dias)": "sla_cd_dias",
    "Prazo Transporte (Dias)": "prazo_transporte_dias",
    "Prazo Total Previsto (Dias)": "prazo_total_previsto_dias",
    "Tempo CD Realizado": "tempo_cd_realizado",
    "Tempo Transporte Realizado": "tempo_transporte_realizado",
    "Tempo Total Realizado": "tempo_total_realizado",
    "Atraso CD (Dias)": "atraso_cd_dias",
    "Atraso Transporte (Dias)": "atraso_transporte_dias",
}

DATE_COLS = [
    "data_pedido", "data_separacao", "data_faturamento", "data_expedicao",
    "data_entrega_prevista", "data_entrega_realizada",
]

NUMERIC_COLS = [
    "quantidade", "peso", "sla_cd_dias", "prazo_transporte_dias",
    "prazo_total_previsto_dias", "tempo_cd_realizado", "tempo_transporte_realizado",
    "tempo_total_realizado", "atraso_cd_dias", "atraso_transporte_dias",
]


def parse_brl(series: pd.Series) -> pd.Series:
    """Parse sheet-formatted currency strings like 'R$ 1,033.66' (comma = thousands,
    dot = decimal) into floats."""
    cleaned = series.astype(str).str.replace("R$", "", regex=False).str.strip()
    cleaned = cleaned.str.replace(",", "", regex=False)
    return pd.to_numeric(cleaned, errors="coerce")


@st.cache_data(show_spinner=False)
def load_pedidos(path: str = "data/pedidos.csv") -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8").rename(columns=PEDIDOS_COLUMN_MAP)

    for col in DATE_COLS:
        df[col] = pd.to_datetime(df[col], format="%d/%m/%Y", errors="coerce")

    df["valor_pedido"] = parse_brl(df["valor_pedido"])
    df["custo_frete"] = parse_brl(df["custo_frete"])

    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["on_time"] = df["atraso"].str.strip().eq("Não")
    df["regiao"] = df["uf"].map(UF_TO_REGIAO)
    df["mes"] = df["data_pedido"].dt.to_period("M").dt.to_timestamp()

    return df


@st.cache_data(show_spinner=False)
def load_prazos_cd(path: str = "data/prazos_cd.csv") -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8").rename(
        columns={"Modalidade": "modalidade", "SLA (Dias)": "sla_dias"}
    )
    df["sla_dias"] = pd.to_numeric(df["sla_dias"], errors="coerce")
    return df


@st.cache_data(show_spinner=False)
def load_prazos_transporte(path: str = "data/prazos_transporte.csv") -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8").rename(
        columns={
            "UF": "uf",
            "Transportadora": "transportadora",
            "Modalidade": "modalidade",
            "Prazo (Dias)": "prazo_dias",
        }
    )
    df["prazo_dias"] = pd.to_numeric(df["prazo_dias"], errors="coerce")
    return df
