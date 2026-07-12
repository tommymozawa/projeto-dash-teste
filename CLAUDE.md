# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

All 3 pages implemented and smoke-tested (including a clean-venv install from
`requirements.txt` only, simulating Streamlit Community Cloud). Not yet pushed to git/deployed —
that requires the user's GitHub/Streamlit Cloud accounts.

Dev commands:
- Activate venv: `.venv/Scripts/activate` (or run `.venv/Scripts/python.exe` directly on Windows)
- Install deps: `.venv/Scripts/python.exe -m pip install -r requirements.txt`
- Run the app: `.venv/Scripts/python.exe -m streamlit run app.py`

## Architecture

- `app.py` — single entry point. Loads `data/pedidos.csv` once, renders the sidebar filters once,
  then routes to one of the 3 views via `st.navigation`/`st.Page`. This is why the views live in
  `views/` rather than the Streamlit-reserved `pages/` directory name (would auto-inject into nav
  and conflict with the explicit `st.navigation()` call).
- `core/data_loader.py` — CSV → typed DataFrame (dates, BRL currency strings, derived
  `on_time`/`regiao`/`mes` columns), `@st.cache_data`.
- `core/metrics.py` — all aggregations (KPIs, monthly/carrier/UF/region summaries, top products)
  operate on an already-filtered DataFrame; nothing here touches `st.session_state`.
- `core/filters.py` — owns `st.session_state["date_range"/"preset"/"modalidade"/"canal"]`;
  `apply_filters()` is the single place row-filtering logic lives.
- `core/theme.py` / `core/components.py` — design system. Always render charts through
  `components.render_chart()` and wrap them in `components.chart_card()` — see the Streamlit
  gotchas section below for why bypassing these silently breaks colors/backgrounds.
- `core/charts.py` — shared choropleth builder (`build_uf_choropleth`), reused by
  `views/desempenho_geral.py` (Custo por UF) and `views/por_regiao.py` (Receita/Custo por UF).
- `core/regions.py` — static `UF_TO_REGIAO` mapping; the base has no región column.

## Objective

Build a complete, interactive logistics dashboard (Python + Streamlit + Plotly) for "TommyStore
Brasil", an electronics retailer. Visual bar is high: dark-mode premium, agency-level design
quality. Full requirements (KPIs, charts, layout, design tokens, filters) are specified in
`prompt.txt` — read it in full before implementing; it is the source of truth, not this summary.

Key structural requirements from `prompt.txt`:
- 3 pages: **Desempenho Geral**, **Transportadoras**, **Por Região**.
- Global filters on every page: período (date range, bounded by first order date → last delivery
  date), Modalidade, Canal de Venda.
- Numbers formatted in Brazilian format: `R$ 1.234.567,89`.
- Target deploy: Streamlit Community Cloud (free tier) — keep dependencies deploy-friendly.
- Do not invent numbers — all KPIs/charts must be aggregated from the real sheet data below.

## Data source

Google Sheets (spreadsheet id `1PbS-Xc9BBVHVVwa7QY49PC1xTqJOzy2Pz_4Jq8n8vys`, title
`Teste_IA_Looker`), owned by the project user (tommy.mozawa@gmail.com):
https://docs.google.com/spreadsheets/d/1PbS-Xc9BBVHVVwa7QY49PC1xTqJOzy2Pz_4Jq8n8vys/edit

It has 3 tabs, verified directly against the live sheet and re-confirmed against the exported
CSVs in `data/`:

### Aba 1 - Base de Pedidos (gid=0) → `data/pedidos.csv`
433 order rows (`PED-1000`...`PED-1432`), all dated in 2023 (a few deliveries roll into early
Jan 2024). One row = one order. Columns, in order:

| Column | Notes |
|---|---|
| ID Pedido | `PED-####` |
| Data Pedido | date, `dd/mm/aaaa` |
| Data Separação | date |
| Data Faturamento | date |
| Data Expedição | date |
| Data Entrega Prevista | date |
| Data Entrega Realizada | date |
| Status | e.g. `Entregue` |
| Atraso | `Sim`/`Não` — whether the order was late overall |
| UF | Brazilian state code |
| Cidade | `"UF - Cidade"` placeholder pattern, not a real city name |
| Transportadora | carrier, exactly 6 values: TNT, Jamef, Loggi, Sedex, Braspress, Jadlog |
| Modalidade | `Normal` or `Expressa` (matches Aba 2/3) |
| Valor Pedido | currency, `R$ 1,234.56` formatted as-is in the sheet (US-style thousands/decimal) |
| Custo Frete | currency, same formatting |
| SKU | `SKU-####` |
| Quantidade | int |
| Peso | float (kg) |
| Cliente | `Cliente ##` placeholder |
| Canal de Venda | `App`, `Site`, `Marketplace` |
| Método Pagamento | `Pix`, `Boleto`, `Cartão de Crédito` |
| SLA CD (Dias) | expected CD (distribution center) processing days |
| Prazo Transporte (Dias) | expected carrier transit days |
| Prazo Total Previsto (Dias) | = SLA CD + Prazo Transporte |
| Tempo CD Realizado | actual CD days |
| Tempo Transporte Realizado | actual transit days |
| Tempo Total Realizado | actual total days |
| Atraso CD (Dias) | actual − expected for CD leg (can be negative = ahead of schedule) |
| Atraso Transporte (Dias) | actual − expected for transport leg |

### Aba 2 - Prazos de CD (gid=1068539591) → `data/prazos_cd.csv`
Lookup table, 2 data rows: `Modalidade → SLA (Dias)` (`Expressa`=1, `Normal`=2). This is the
source of truth for expected CD processing time per modalidade — matches the `SLA CD (Dias)`
column in Aba 1.

### Aba 3 - Prazos de Transporte (gid=217384261) → `data/prazos_transporte.csv`
Lookup table: `UF, Transportadora, Modalidade, Prazo (Dias)` — 324 data rows, one per
UF × Transportadora × Modalidade combination (27 UFs × 6 carriers × 2 modalidades). This is
the source of truth for expected transport time, and is what `Prazo Transporte (Dias)` in Aba 1
is derived from — useful for validating/recomputing prazos previstos or for what-if analysis by
region/carrier not present in a given order.

## Data snapshot policy

Per the approved implementation plan, the deployed app reads from the static CSV snapshots in
`data/`, not live from Google Sheets (simpler and more reliable on Streamlit Community Cloud's
free tier, no credentials to manage at deploy time). Re-export via Google Sheets' `File > Download
> CSV` (or the `.../export?format=csv&gid=<gid>` URL pattern) if the source sheet changes;
`scripts/fetch_data.py` documents/automates this. Each CSV is exported straight from Sheets, which
correctly quotes currency fields containing thousands-separator commas (e.g. `"R$ 1,033.66"`) —
preserve that quoting on any re-export.

## Working with the sheet

The `google-sheets-analytics` MCP server is configured but its OAuth token
(`google-sheet-analytics-mcp/data/token.json`) is currently invalid/expired — calls to it fail
with "Authentication failed". Until re-authenticated, read sheet data via the Google Drive
connector (`mcp__claude_ai_Google_Drive__read_file_content`, which converts the spreadsheet to
markdown/CSV, but truncates on large sheets — not reliable for a full 400+ row export) or Chrome
browser automation (navigating directly to the `export?format=csv&gid=<gid>` URL triggers a full,
correctly-quoted CSV download), not the Sheets MCP.

**Caution when using Chrome browser automation on this sheet**: clicking the Name Box (cell
reference box, top-left of the toolbar) does not always reliably focus it before typing a cell
reference — a stray "A1" was once typed directly into a grid cell (`O986` on Aba 3) as a result
and had to be manually cleared. Take a screenshot to confirm the Name Box shows a text-input state
(highlighted/editable) before typing a cell reference into it.

## Streamlit/Plotly gotchas (installed: streamlit 1.59.1, plotly 5.24.1)

- **`st.plotly_chart(fig, theme=None)` does not reliably prevent Streamlit from overriding the
  figure's background/font colors** — even with a custom template registered via
  `pio.templates.default`, `paper_bgcolor`/`plot_bgcolor`/legend & axis font colors were observed
  being silently replaced with the app's theme colors. Fix: `core/components.py::render_chart()`
  forces these explicitly on the figure itself (`fig.update_layout(...)`,
  `fig.update_xaxes/yaxes(...)`) right before rendering — always render charts through
  `render_chart()`, not a bare `st.plotly_chart()` call, or this bug resurfaces per-chart.
- **`st.container(border=True)` renders as `div[data-testid="stLayoutWrapper"]`** in this version,
  not the older `stVerticalBlockBorderWrapper` — CSS targeting bordered containers (see
  `core/theme.py`'s `.chart-card-marker` rule) must use the current testid. Verify with browser
  devtools/`javascript_tool` if a future Streamlit upgrade breaks card styling again — don't
  assume the testid name from older Streamlit docs/tutorials.
- Splitting an HTML wrapper `<div>` across two separate `st.markdown()` calls (open tag in one
  call, content via other Streamlit elements, close tag in a later call) does **not** reliably
  nest — each Streamlit element is its own DOM sibling. Use `st.container(border=True)` for real
  card-like wrapping instead (see `chart_card()` in `core/components.py`).
- `use_container_width` is deprecated in this Streamlit version in favor of `width="stretch"`
  (`width="content"` for the False case) — already used throughout `core/components.py`.
- `pandas.Styler.background_gradient()` (used for the SLA/OTD heatmap tables) requires
  **matplotlib** at runtime (`ImportError: background_gradient requires matplotlib` otherwise) —
  it's in `requirements.txt` but isn't a transitive dependency of pandas/streamlit, so don't drop
  it if trimming dependencies.
- Brazil states GeoJSON for choropleths lives at `assets/geo/brazil_states.geojson` (from
  `codeforamerica/click_that_hood`, join key `properties.sigla` = UF code). For `px.choropleth`,
  also set `fig.update_geos(bgcolor="rgba(0,0,0,0)", landcolor="rgba(61,10,16,0.06)")` or the
  ocean/no-data land area renders as a stark white rectangle clashing with the chart card.
