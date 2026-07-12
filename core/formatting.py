def brl(value: float) -> str:
    """Format a number as Brazilian currency: R$ 1.234.567,89"""
    if value is None or value != value:  # NaN check without importing numpy/pandas here
        return "R$ 0,00"
    s = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {s}"


def brl_compact(value: float) -> str:
    """Compact Brazilian-formatted currency for tight spaces, e.g. R$ 336,7 mil."""
    if value is None or value != value:
        return "R$ 0"
    if abs(value) >= 1_000_000:
        return f"R$ {value / 1_000_000:.1f}".replace(".", ",") + " mi"
    if abs(value) >= 1_000:
        return f"R$ {value / 1_000:.1f}".replace(".", ",") + " mil"
    return brl(value)


def pct(value: float, decimals: int = 1) -> str:
    if value is None or value != value:
        return "-"
    return f"{value:.{decimals}f}%".replace(".", ",")


def delta_vs_meta(valor: float, meta: float, higher_is_better: bool = True):
    """Returns (diff_pct, arrow, status) comparing valor against meta.

    status is 'good' or 'critical' depending on whether the direction of the
    deviation is favorable, given higher_is_better.
    """
    if meta == 0:
        diff_pct = 0.0
    else:
        diff_pct = (valor - meta) / meta * 100
    above = diff_pct >= 0
    good = above if higher_is_better else not above
    arrow = "▲" if above else "▼"
    status = "good" if good else "critical"
    return diff_pct, arrow, status
