import pandas as pd

# ---- KPIs (Página 1) --------------------------------------------------

def kpi_venda_total(df: pd.DataFrame) -> float:
    return df["valor_pedido"].sum()


def kpi_custo_total(df: pd.DataFrame) -> float:
    return df["custo_frete"].sum()


def kpi_otd_pct(df: pd.DataFrame) -> float:
    if len(df) == 0:
        return 0.0
    return df["on_time"].mean() * 100


def kpi_total_pedidos(df: pd.DataFrame) -> int:
    return len(df)


# ---- Agregações mensais (Página 1) ------------------------------------

def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    if len(df) == 0:
        return pd.DataFrame(columns=[
            "mes", "pedidos", "receita", "custo", "otd_pct",
            "sla_cd_medio", "prazo_transporte_medio", "prazo_total_previsto_medio",
            "tempo_total_realizado_medio",
        ])
    g = df.groupby("mes", as_index=False).agg(
        pedidos=("id_pedido", "count"),
        receita=("valor_pedido", "sum"),
        custo=("custo_frete", "sum"),
        otd_pct=("on_time", lambda s: s.mean() * 100),
        sla_cd_medio=("sla_cd_dias", "mean"),
        prazo_transporte_medio=("prazo_transporte_dias", "mean"),
        prazo_total_previsto_medio=("prazo_total_previsto_dias", "mean"),
        tempo_total_realizado_medio=("tempo_total_realizado", "mean"),
    ).sort_values("mes")
    return g


# ---- Agregações por transportadora (Página 1 e 2) ----------------------

def carrier_summary(df: pd.DataFrame) -> pd.DataFrame:
    if len(df) == 0:
        return pd.DataFrame(columns=[
            "transportadora", "volume", "sla_global_pct", "prazo_realizado_medio",
            "custo_total_frete", "custo_por_kg", "peso_total",
        ])
    g = df.groupby("transportadora", as_index=False).agg(
        volume=("id_pedido", "count"),
        sla_global_pct=("on_time", lambda s: s.mean() * 100),
        prazo_realizado_medio=("tempo_total_realizado", "mean"),
        custo_total_frete=("custo_frete", "sum"),
        peso_total=("peso", "sum"),
    )
    g["custo_por_kg"] = g["custo_total_frete"] / g["peso_total"]
    return g.sort_values("volume", ascending=False)


# ---- Agregações por UF (Página 1) --------------------------------------

def uf_summary(df: pd.DataFrame) -> pd.DataFrame:
    if len(df) == 0:
        return pd.DataFrame(columns=["uf", "pedidos", "receita", "custo"])
    g = df.groupby("uf", as_index=False).agg(
        pedidos=("id_pedido", "count"),
        receita=("valor_pedido", "sum"),
        custo=("custo_frete", "sum"),
    )
    return g


# ---- Agregações por região (Página 3) ----------------------------------

def region_summary(df: pd.DataFrame) -> pd.DataFrame:
    if len(df) == 0:
        return pd.DataFrame(columns=[
            "regiao", "pedidos", "receita", "custo", "otd_pct", "prazo_medio",
            "tempo_cd_medio", "tempo_transporte_medio",
        ])
    g = df.groupby("regiao", as_index=False).agg(
        pedidos=("id_pedido", "count"),
        receita=("valor_pedido", "sum"),
        custo=("custo_frete", "sum"),
        otd_pct=("on_time", lambda s: s.mean() * 100),
        prazo_medio=("tempo_total_realizado", "mean"),
        tempo_cd_medio=("tempo_cd_realizado", "mean"),
        tempo_transporte_medio=("tempo_transporte_realizado", "mean"),
    )
    return g


# ---- Top produtos (Página 1) -------------------------------------------

def top_produtos(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if len(df) == 0:
        return pd.DataFrame(columns=["sku", "quantidade", "receita"])
    g = df.groupby("sku", as_index=False).agg(
        quantidade=("quantidade", "sum"),
        receita=("valor_pedido", "sum"),
    ).sort_values("quantidade", ascending=False)
    return g.head(n)


# ---- Verificação (uso em dev) -------------------------------------------

def otd_consistency_check(df: pd.DataFrame) -> float:
    """Fraction of rows where Atraso agrees with tempo_total_realizado <= prazo previsto."""
    calc = df["tempo_total_realizado"] <= df["prazo_total_previsto_dias"]
    return (df["on_time"] == calc).mean()
