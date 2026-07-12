import json

import plotly.express as px
import streamlit as st


@st.cache_resource
def load_brazil_geojson(path: str = "assets/geo/brazil_states.geojson"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_uf_choropleth(uf_df, value_col: str, color_scale: str, colorbar_title: str,
                         hover_extra: dict = None):
    hover_data = {value_col: ":.2f", "uf": False}
    if hover_extra:
        hover_data.update(hover_extra)
    fig = px.choropleth(
        uf_df, geojson=load_brazil_geojson(), locations="uf", featureidkey="properties.sigla",
        color=value_col, color_continuous_scale=color_scale, scope="south america",
        hover_name="uf", hover_data=hover_data,
    )
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)",
                     landcolor="rgba(61,10,16,0.06)")
    fig.update_layout(coloraxis_colorbar_title=colorbar_title)
    return fig
